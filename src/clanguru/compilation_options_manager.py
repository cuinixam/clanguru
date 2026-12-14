import functools
import io
import json
import os
import re
import shlex
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from mashumaro import DataClassDictMixin
from mashumaro.config import TO_DICT_ADD_OMIT_NONE_FLAG, BaseConfig
from mashumaro.mixins.json import DataClassJSONMixin
from mashumaro.types import SerializableType
from py_app_dev.core.exceptions import UserNotificationException
from py_app_dev.core.subprocess import SubprocessExecutor


def split_command(command: str) -> list[str]:
    r"""
    Split a compilation database ``command`` string into arguments.

    Quotes are removed, so ``-DMACRO=""`` yields an empty macro value instead of the
    string literal ``""``.

    The backslash rule follows the shell that wrote the command. On Windows it is a path
    separator, so ``-IC:\inc`` must survive intact. Everywhere else it is an escape, so
    ``-DVERSION=\"1.0\"`` must yield the quoted value ``"1.0"``.
    """
    lexer = shlex.shlex(command, posix=True)
    lexer.whitespace_split = True
    if os.name == "nt":
        lexer.escape = ""
    return list(lexer)


class PathField(SerializableType):
    def _serialize(self) -> str:
        return str(self)

    @classmethod
    def _deserialize(cls, value: str) -> Path:
        return Path(value)


@dataclass
class CompileCommand(DataClassDictMixin):
    directory: Path
    #: The source file to compile
    file: Path
    arguments: list[str] | None = None
    command: str | None = None
    output: Path | None = None

    class Config(BaseConfig):
        code_generation_options: ClassVar[list[str]] = [TO_DICT_ADD_OMIT_NONE_FLAG]

    def get_compiler(self) -> Path | None:
        """The compiler as the build system invoked it, from the first token of the command."""
        if self.arguments:
            return Path(self.arguments[0])
        if self.command:
            return Path(split_command(self.command)[0])
        return None

    def get_compile_options(self) -> list[str]:
        options = []
        if self.arguments:
            options = self.arguments
        if self.command:
            options = split_command(self.command)
        return self.clean_up_arguments(options)

    def get_includes_and_defines(self) -> list[str]:
        return _filter_preprocessor_options(self.get_compile_options())

    def get_file_path(self) -> Path:
        return self.file if self.file.is_absolute() else self.directory / self.file

    def get_output_path(self) -> Path | None:
        return self.output if self.output and self.output.is_absolute() else (self.directory / self.output if self.output else None)

    def clean_up_arguments(self, arguments: list[str]) -> list[str]:
        """
        Clean up the command line to only get the compilation options.

        Ignore the first argument which is the compiler.
        Remove the options for the output and input files.
        Any arguments containing the input or output file names or paths are removed.
        For example: -DStuff -ISome/Path -o output.o input.c -> -DStuff -ISome/Path
        """
        cleaned_args = []
        skip_next = False
        input_filename = self.file.name
        output_filename = self.output.name if self.output else None

        for arg in arguments[1:]:  # Skip the first argument (compiler)
            if skip_next:
                skip_next = False
                continue

            # Skip -o and its value
            if arg == "-o":
                skip_next = True
                continue

            # Skip -c option
            if arg == "-c":
                continue

            # Skip arguments containing input or output file names or paths
            if input_filename in arg or (output_filename and output_filename in arg):
                continue

            # Keep all other arguments
            cleaned_args.append(arg)

        return cleaned_args


@dataclass
class CompilationDatabase(DataClassJSONMixin):
    commands: list[CompileCommand]

    def get_compile_commands(self, file: Path) -> list[CompileCommand]:
        file_path = Path(os.path.normpath(file))
        return [command for command in self.commands if Path(os.path.normpath(command.get_file_path())) == file_path]

    def get_output_files(self) -> list[Path]:
        result = []
        for command in self.commands:
            output_path = command.get_output_path()
            if output_path and output_path not in result:
                result.append(output_path)
        return result

    class Config(BaseConfig):
        code_generation_options: ClassVar[list[str]] = [TO_DICT_ADD_OMIT_NONE_FLAG]

    @classmethod
    def from_json_file(cls, file_path: Path) -> "CompilationDatabase":
        try:
            result = cls.from_dict({"commands": json.loads(file_path.read_text())})
        except Exception as e:
            output = io.StringIO()
            traceback.print_exc(file=output)
            raise UserNotificationException(output.getvalue()) from e
        return result

    def to_json_string(self) -> str:
        return json.dumps(self.to_dict(omit_none=True)["commands"], indent=2)

    def to_json_file(self, file_path: Path) -> None:
        file_path.write_text(self.to_json_string())


class CompilationOptionsManager:
    def __init__(self, compilation_database: Path | None = None, no_default: bool = False):
        self.compilation_database: CompilationDatabase | None = CompilationDatabase.from_json_file(compilation_database) if compilation_database else None
        self.no_default = no_default
        self.default_options: list[str] = []

    def get_compile_options(self, file: Path) -> list[str]:
        if self.compilation_database:
            commands: list[CompileCommand] = self.compilation_database.get_compile_commands(file)
            # TODO: how to handle multiple commands for the same file?
            if commands:
                return commands[0].get_compile_options()
        return [] if self.no_default else self.default_options

    def get_includes_and_defines(self, file: Path, header_sources: list[Path] | None = None) -> list[str]:
        """
        The preprocessor options of ``file``.

        A file without an entry (a header) gets the options common to the entries of ``header_sources``,
        or of the whole database when that list is empty. ``None`` keeps the default options.
        """
        if self.compilation_database:
            commands: list[CompileCommand] = self.compilation_database.get_compile_commands(file)
            if commands:
                return [*commands[0].get_includes_and_defines(), *system_include_args(commands[0])]
            if header_sources is not None:
                header_commands = self._get_header_source_commands(header_sources)
                if header_commands:
                    return [*_common_preprocessor_options(header_commands), *system_include_args(header_commands[0])]
        return [] if self.no_default else _filter_preprocessor_options(self.default_options)

    def _get_header_source_commands(self, header_sources: list[Path]) -> list[CompileCommand]:
        if not self.compilation_database:
            return []
        if not header_sources:
            return self.compilation_database.commands
        commands: list[CompileCommand] = []
        for source in header_sources:
            source_commands = self.compilation_database.get_compile_commands(source.absolute())
            if not source_commands:
                raise UserNotificationException(f"The header source '{source}' has no entry in the compilation database.")
            commands.append(source_commands[0])
        return commands

    def set_default_options(self, options: list[str]) -> None:
        self.default_options = options


SEARCH_LIST_START = "#include <...> search starts here:"
SEARCH_LIST_END = "End of search list."
FRAMEWORK_NOTE = " (framework directory)"
C_SUFFIXES = (".c", ".h")
#: Only a gcc or clang driver is run: a compile database can name any program.
COMPILER_NAME = re.compile(r"(.+-)?(gcc|g\+\+|cc|c\+\+|clang|clang\+\+)(-[0-9.]+)?")


def parse_system_include_args(compiler_output: str) -> list[str]:
    """
    The libclang arguments for the folders of a gcc or clang `-E -v` search list.

    All folders are kept, the compiler's builtin headers too: libclang from pip ships none.
    Folders are normalised, since relocated toolchains print them with `..` parts.
    """
    lines = [line.strip() for line in compiler_output.splitlines()]
    if SEARCH_LIST_START not in lines or SEARCH_LIST_END not in lines:
        return []
    start = lines.index(SEARCH_LIST_START) + 1
    args: list[str] = []
    for line in lines[start : lines.index(SEARCH_LIST_END, start)]:
        flag = "-iframework" if line.endswith(FRAMEWORK_NOTE) else "-isystem"
        args.extend([flag, os.path.normpath(line.removesuffix(FRAMEWORK_NOTE))])
    return args


@functools.cache
def compiler_system_include_args(compiler: Path, language: str) -> tuple[str, ...]:
    """Ask the compiler once per run: a compile command never names its own system include folders, and libclang does not know them."""
    command: list[str | Path] = [compiler, "-E", "-v", "-x", language, os.devnull]
    try:
        # LC_ALL=C: gcc translates the search-list markers.
        result = SubprocessExecutor(command, env={**os.environ, "LC_ALL": "C"}, capture_output=True, print_output=False).execute(handle_errors=False)
    except (UserNotificationException, OSError):
        return ()
    return tuple(parse_system_include_args(result.stdout)) if result else ()


def system_include_args(command: CompileCommand) -> list[str]:
    compiler = command.get_compiler()
    if not compiler or not COMPILER_NAME.fullmatch(compiler.stem):
        return []
    if len(compiler.parts) > 1 and not compiler.is_absolute():
        compiler = command.directory / compiler
    language = "c" if command.file.suffix in C_SUFFIXES else "c++"
    return list(compiler_system_include_args(compiler, language))


#: Options that decide what the preprocessor sees: include paths, macros and forced includes.
PREPROCESSOR_OPTIONS = ("-I", "-D", "-U", "-isystem", "-iquote", "-idirafter", "-include", "-imacros")


def _group_preprocessor_options(options: list[str]) -> list[tuple[str, ...]]:
    """Group the preprocessor options, each with its value when passed as a separate argument."""
    groups: list[tuple[str, ...]] = []
    take_next = False
    for option in options:
        if take_next:
            groups[-1] = (*groups[-1], option)
            take_next = False
        elif option in PREPROCESSOR_OPTIONS:
            groups.append((option,))
            take_next = True
        elif option.startswith(PREPROCESSOR_OPTIONS):
            groups.append((option,))
    return groups


def _filter_preprocessor_options(options: list[str]) -> list[str]:
    """Keep only the preprocessor options (including their values when passed as separate arguments)."""
    return [argument for group in _group_preprocessor_options(options) for argument in group]


def _common_preprocessor_options(commands: list[CompileCommand]) -> list[str]:
    """The preprocessor options every command has, in the order of the first command."""
    groups_per_command = [_group_preprocessor_options(command.get_compile_options()) for command in commands]
    common = [group for group in groups_per_command[0] if all(group in groups for groups in groups_per_command[1:])]
    return [argument for group in common for argument in group]


def filter_compilation_database(compilation_database: CompilationDatabase, source_files: list[Path]) -> CompilationDatabase:
    """
    Return a filtered ``CompilationDatabase`` containing only commands for the requested source files.

    Each item in ``source_files`` is interpreted in one of two ways:
    * Absolute (or explicitly relative path with directories): we require a normalized (but not symlink-resolved) full path match.
    * Bare filename (no directory components): we match any command whose input file's basename equals that filename.
    """

    def _normalize_path(p: Path) -> Path:
        return Path(os.path.normpath(str(p)))

    requested_full_paths: set[Path] = set()
    requested_basenames: set[str] = set()

    for source_file in source_files:
        source_file_path = Path(source_file)
        if source_file_path.is_absolute() or source_file_path.parent != Path("."):
            requested_full_paths.add(_normalize_path(source_file_path if source_file_path.is_absolute() else (Path.cwd() / source_file_path)))
        else:
            requested_basenames.add(source_file_path.name)

    matched: list[CompileCommand] = []
    for cmd in compilation_database.commands:
        cmd_path = cmd.get_file_path()
        cmd_full_norm = _normalize_path(cmd_path if cmd_path.is_absolute() else (Path.cwd() / cmd_path))
        if cmd_full_norm in requested_full_paths or cmd_path.name in requested_basenames:
            matched.append(cmd)

    return CompilationDatabase(commands=matched)
