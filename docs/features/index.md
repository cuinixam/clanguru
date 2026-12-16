# ✨ Features

Clanguru provides four main capabilities for C/C++ code analysis and utility operations:

## Documentation Generation

Clanguru offers a minimal yet effective way to generate documentation for your C/C++ code without relying on complex systems like Doxygen. It supports multiple output formats:

### Basic Usage

```shell
clanguru docs --source-file path/to/your/file.c --output-file path/to/output.md
```

### Output Formats

**Myst Markdown (default)**
```shell
clanguru docs --source-file src/example.c --output-file docs/example.md --format myst
```

**RestructuredText**
```shell
clanguru docs --source-file src/example.c --output-file docs/example.rst --format rst
```

### Page Layout

The page shows the file from top to bottom. A source file (`.c`, `.cpp`) and a header render the same way.

- A comment with a doc tag (see "Tagged Documentation Blocks" below) becomes text, or a trace item for `@trace`, at the place where it stands. Its lines are left out of the code.
- All other lines become code blocks, with their real line numbers. Blank lines at the start and the end of a code block are dropped.
- A comment without a doc tag stays in the code as you wrote it.
- A doc comment counts only when it stands alone on its lines. A doc comment on a line with code stays in the code.
- A doc comment inside a function or struct body also counts. It splits the code there.
- Only active doc comments count. A doc comment in an `#if` branch that the preprocessor skips stays in the code block as plain code and creates no trace item. A variant documents only what it compiles. Inactive branches stay on the page. The `#if` line itself is active, so a doc comment directly above it counts even when the branch is skipped: put the comment inside the branch.

Header `door.h`:

```c
/**
 * @docs
 * Door switch driver interface.
 * @enddocs
 */
#ifndef DOOR_H
#define DOOR_H

/**
 * @trace Debounce time
 * type: impl
 * id: SWIMPL_DS-001
 * implements: SWDD_DS-100
 */
#define DOOR_DEBOUNCE_MS 20

/**
 * @trace Door states
 * type: impl
 * id: SWIMPL_DS-002
 * implements: SWDD_DS-101
 */
typedef enum
{
    DOOR_CLOSED,
    DOOR_OPEN
} door_state_t;

#if DOOR_HAS_LOCK
/**
 * @trace Lock the door
 * type: impl
 * id: SWIMPL_DS-003
 */
void door_lock(void);
#endif

#endif /* DOOR_H */
```

The compilation database has one entry, `door.c`, compiled with `-DDOOR_HAS_LOCK=0`. Running:

```shell
clanguru docs --source-file door.h --output-file door.md --compilation-database compile_commands.json
```

Output (Myst Markdown):

````md
# door.h

Door switch driver interface.

```{code-block} c
:linenos:
:lineno-start: 6

#ifndef DOOR_H
#define DOOR_H
```

```{impl} Debounce time
:id: SWIMPL_DS-001
:implements: SWDD_DS-100
```


```{code-block} c
:linenos:
:lineno-start: 15

#define DOOR_DEBOUNCE_MS 20
```

```{impl} Door states
:id: SWIMPL_DS-002
:implements: SWDD_DS-101
```


```{code-block} c
:linenos:
:lineno-start: 23

typedef enum
{
    DOOR_CLOSED,
    DOOR_OPEN
} door_state_t;

#if DOOR_HAS_LOCK
/**
 * @trace Lock the door
 * type: impl
 * id: SWIMPL_DS-003
 */
void door_lock(void);
#endif

#endif /* DOOR_H */
```
````

The `#if DOOR_HAS_LOCK` branch is inactive, so its `@trace` comment stays in the code and `SWIMPL_DS-003` is not created.

A comment above a prototype in a header appears only on the page of the header, not on the page of the source file that defines the function. Each trace item has one place, so its ID stays unique.

Changed output: earlier versions put one section per function under `Functions` and `Classes`, and also showed the comment above a prototype in a header in the section of the function. To keep the trace items you wrote above prototypes, document the header too.

### Compilation Database Support

Specify a compilation database to give the file its compile options. Clanguru needs them to find the included headers and to tell the active `#if` branches from the inactive ones:

```shell
clanguru docs --source-file src/example.c --output-file docs/example.md --compilation-database compile_commands.json
```

A source file uses the options of its entry in the database. A header has no entry of its own, so clanguru takes its options in this order (the same holds for a source file without an entry):

1. With `--header-source`, the options common to the named sources. Repeat the option to name several sources. A named source without an entry in the database stops the run with an error.
2. Without `--header-source`, the options common to all entries of the database.

```shell
clanguru docs --source-file include/door.h --output-file docs/door.md --compilation-database compile_commands.json --header-source src/door.c --header-source src/door_lock.c
```

Without `--compilation-database`, `docs` renders the file without options and writes a warning that the active and inactive `#if` branches of the file cannot be told apart.

### Source Links

Add `--source-links` to put a link to the source location right above each code block.

```shell
clanguru docs --source-file src/example.c --output-file docs/example.md --source-links --project-root .
```

The link has the form `[<path>:<line>](source:<path>#<line>)`, for example:

```md
[components/light_controller/src/light_controller.c:42](source:components/light_controller/src/light_controller.c#42)
```

The line is the first line of the code block. With `--project-root` the path is relative to that folder. Without it the path is absolute. The switch is off by default, so the output does not change unless you ask for it.

Source links work for Markdown and Myst Markdown only. With `--format rst` the command stops with an error.

Clanguru does not resolve the link. The tool that builds your report decides where it points. If you build with MyST, add `source` to `myst_url_schemes` in `conf.py`, or MyST drops the link.

### Tagged Documentation Blocks

Only tagged blocks (and `@trace` blocks, see below) reach the output as text. Wrap the text you want to emit in a tag pair:

| Opening | Closing     | When it is emitted                                     |
| ------- | ----------- | ------------------------------------------------------ |
| `@docs` | `@enddocs`  | Always (format-neutral).                               |
| `@md`   | `@endmd`    | Only when generating Markdown or Myst Markdown.        |
| `@rst`  | `@endrst`   | Only when generating RestructuredText.                 |

A comment may contain multiple tagged blocks; they are emitted in source order. Tags also accept the backslash form (`\docs`/`\endrst`/…) to play nicely with Doxygen-flavoured comments.

A comment with only `@rst` blocks is left out of the code, and renders nothing in Markdown. The same holds for a comment with only `@md` blocks in RestructuredText.

```c
/**
 * @rst
 * .. impl:: Sum Implementation
 *    :id: IMPL-SUM-001
 * @endrst
 */
int sum(int a, int b) { return a + b; }
```

### Trace Blocks

A `@trace` block describes a `sphinx-needs` item in a format-neutral syntax. Clanguru renders it as an RST directive or as a MyST fence, so you do not rewrite the comment when you switch the output format.

```c
/**
 * @trace Debounce door switch
 * type: impl
 * id: SWIMPL_DS-001
 * implements: SWDD_DS-100,
 *   SWDD_DS-101
 */
int debounce(void) { return 0; }
```

RST output:

```rst
.. impl:: Debounce door switch
   :id: SWIMPL_DS-001
   :implements: SWDD_DS-100, SWDD_DS-101
```

MyST output (plain Markdown output gets the same fence):

````md
```{impl} Debounce door switch
:id: SWIMPL_DS-001
:implements: SWDD_DS-100, SWDD_DS-101
```
````

Rules:

- The first line is the title. `key: value` option lines follow. A trace without a title is allowed and renders as `.. impl::`.
- The trace ends at the first empty line, at `@enddocs`, or at the end of the comment. There is no end tag.
- A line indented deeper than the keys continues the previous value. Clanguru joins the parts with one space, so each option stays on one line.
- `type` is required. It is the directive name. Any name is accepted; clanguru does not read the `needs_types` of your project.
- Type and links are separate options, because a link name does not tell the type.
- A trace has no content.
- A `@trace` block works inside and outside a `@docs` block, in source order. The backslash form `\trace` also works.
- A `@trace` inside an `@rst` or `@md` block belongs to that block and appears only in that output format.
- Jinja placeholders are resolved before the trace is rendered, as in the other blocks.
- A trace without `type`, or with a line that is neither `key: value` nor a continuation, stops the run with an error that names the file and the line of the comment.

### Placeholder Expansion

Each tagged block is rendered as a [Jinja2](https://jinja.palletsprojects.com/) template before being emitted. A `gtest` namespace is exposed when the code right after the comment starts with a GoogleTest macro call (`TEST`, `TEST_P`, `TEST_F`, `TYPED_TEST`, `TYPED_TEST_P`):

| Variable      | Value                                        |
| ------------- | -------------------------------------------- |
| `gtest.suite` | First argument of the macro (the suite name) |
| `gtest.case`  | Second argument (the case name)              |
| `gtest.test`  | Shorthand for `"<suite>.<case>"`             |

This lets a `sphinx-needs` `.. test::` directive match the JUnit `<testcase>` name by construction, so traceability holds without copy-pasting the identifiers:

```cpp
/**
 * @rst
 * .. test:: {{ gtest.test }}
 *    :id: TS_LC-006
 *    :tests: SWDD_LC-100, SWDD_LC-300
 * @endrst
 */
TEST(light_controller, test_light_stays_off) { /* ... */ }
```

Parameterised tests keep the `INSTANTIATE_TEST_SUITE_P` prefix as literal text — only the macro arguments are available to the template:

```cpp
/**
 * @rst
 * .. test:: BlinkPeriodTests/{{ gtest.test }}/*
 *    :id: TS_LC-003
 *    :tests: SWDD_LC-101
 * @endrst
 */
TEST_P(BlinkPeriodTest, CalculatesCorrectBlinkPeriod) { /* ... */ }
```

Undefined variables (for example, `{{ gtest.test }}` above a function that is not a test) raise an error that names the file and the line of the comment, so mistakes surface at doc-generation time rather than downstream in the Sphinx build.

`gtest` is set only for a block directly above a GoogleTest macro. Only plain comments may stand between the block and the macro: no code and no preprocessor line. A comment above an `#ifdef` line does not belong to the test inside it. Put the comment inside the `#ifdef`, directly above the test.

## Mock Generation

Generate C function mocks for unit testing with support for GMock and CMock frameworks.

### Basic Mock Generation

```shell
clanguru mock --source-file src/api.h \
  --symbol function1 --symbol function2 \
  --output-dir tests/mocks \
  --filename api_mock
```

### Extract Symbols from Object Files

Automatically extract symbols from partially linked object files:

```shell
clanguru mock --source-file src/api.h \
  --partial-object-file build/partial.o \
  --output-dir tests/mocks \
  --filename api_mock \
  --mock-type gmock
```

### Pattern-Based Symbol Exclusion

Exclude symbols using glob patterns:

```shell
clanguru mock --source-file src/api.h \
  --symbol function1 --symbol function2 \
  --output-dir tests/mocks \
  --filename api_mock \
  --exclude-symbol-pattern "_internal*" \
  --exclude-symbol-pattern "*_test"
```

### Configuration Files

Use YAML configuration for complex setups:

```yaml
# mock_config.yaml
mock_type: gmock
strict: true
exclude_symbol_patterns:
  - "_internal*"
  - "*_test"
  - "debug_*"
```

```shell
clanguru mock --source-file src/api.h \
  --output-dir tests/mocks \
  --filename api_mock \
  --config-file mock_config.yaml
```

## Python Binding

Test C code from Python through a shared library, without declaring C signatures by hand.

- **Binding**: the generated Python module that declares, with `ctypes`, the functions and variables a piece of C code defines, so Python code can call them in a shared library.
- **Python mock**: a function the C code calls but does not define, answered by a Python callable that the test sets.

```shell
clanguru bind --source-file src/sensor.c \
  --partial-object-file build/sensor_partial.o \
  --compilation-database build/compile_commands.json \
  --output-dir build/sensor \
  --filename sensor_binding \
  --library-name sensor_pytest
```

`bind` writes three files into the output directory:

- `sensor_binding.py`: the binding. It declares the defined functions and variables, the structs and enums they use, one Python mock per undefined function, and each undefined variable.
- `sensor_binding_mocks.c`: one trampoline per undefined function and a zero-initialised definition of each undefined variable. Build it into the shared library together with the code; without it the library does not link.
- `sensor_binding.log`: the symbols `bind` could not support, the excluded ones and the missing ones.

Build the shared library as `sensor_pytest.so` (`.dylib` on macOS, `.dll` on Windows, no `lib` prefix) in the same folder and use it from a test:

```python
from unittest.mock import Mock

import sensor_binding

lib = sensor_binding.load()  # or load(path) for a library somewhere else
lib.sensor_offset.value = 2  # variables are ctypes objects
lib.mocks.read_sensor = Mock(return_value=40)
assert lib.measure(3) == 42
lib.mocks.read_sensor.assert_called_once_with(3)
assert lib.mocks.unexpected_calls == []
```

A call to an undefined function with no Python mock set returns a zero value and is recorded: `lib.mocks.unexpected_calls` lists the function name once per such call. A Python mock of a function that returns a pointer returns an address (an `int`) or `None`, because a `ctypes` callback can only return simple types. Setting a Python mock to `None` removes it. The library is loaded once per process, so every `load()` removes the Python mocks and clears `unexpected_calls`: call it at the start of each test.

An array parameter is passed as a pointer, as in C: give the binding a `ctypes` array, and index the pointer a Python mock receives. Arrays of arrays as parameters and pointers to arrays are not supported. A `const` variable, defined or undefined, can be read but never written: it lives in read-only memory, and writing it ends the process. An undefined `const` variable is always zero. An anonymous struct or enum that is not the target of a `typedef` has no name to bind; a symbol that uses one is listed in the log.

**Which symbols.** `bind` takes the same options as `mock` and chooses symbols with the same code: every symbol of the partial-link object whose declaration clanguru finds in the source files, minus the `--exclude-symbol-pattern` matches. Undefined symbols get Python mocks, defined symbols go into the binding.

**Strict mode** (`--strict`, the default) fails only when an undefined symbol has no declaration, because the library cannot link then. Unsupported types never fail: the symbol goes to the log. A defined symbol without a declaration is left out of the binding and listed in the log.

**Supported types.** Scalars, pointers, structs and enums. Not supported yet: function pointers, unions, bit fields, variadic functions, and functions that return a struct by value. A function with an unsupported type gets no Python mock; write a C fake for it and link it into the library, or the link fails and names it.

## Object File Analysis

Analyze object file dependencies and generate comprehensive reports for understanding your project's symbol usage and dependencies.

### HTML Dependency Reports

Generate interactive HTML reports showing object dependencies:

```shell
clanguru analyze --compilation-database compile_commands.json --output-file dependencies.html
```

Symbols are read with the toolchain's own `nm`: for a compiler named `<prefix>-gcc` (or
`-g++`, `-cc`, `-c++`) the `<prefix>-nm` next to it is used, so cross-compiled objects work
without any option. Otherwise `nm` from the PATH is used.

### Excel Reports

Create Excel spreadsheets for detailed analysis:

```shell
clanguru analyze --compilation-database compile_commands.json --output-file dependencies.xlsx
```

### Advanced Analysis Options

Include parent dependencies and create traceability matrices:

```shell
clanguru analyze --compilation-database compile_commands.json \
  --output-file dependencies.xlsx \
  --use-parent-deps \
  --create-traceability-matrix
```

### Symbol Filtering

Exclude specific symbol patterns from analysis:

```shell
clanguru analyze --compilation-database compile_commands.json \
  --output-file dependencies.html \
  --exclude-symbol-pattern "_internal*" \
  --exclude-symbol-pattern "test_*"
```

### Linked Symbols Only

Keep only the symbols that made it into the linked binary. Dependencies on code the linker
removed (for example with GCC `--gc-sections` or Green Hills `-delete`) drop out of the report.
When the linker keeps all code, such as Green Hills with `-no_delete`, the report does not change:

```shell
clanguru analyze --compilation-database compile_commands.json \
  --output-file dependencies.html \
  --elf-file build/app.elf
```

clanguru reads the ELF file with the same `nm` as the object files. Symbols match by name, so a
reference from removed code stays when the linker kept its target for another caller, and a removed
global stays when a kept static symbol elsewhere has the same name. With link-time
optimization, renamed copies such as `foo.constprop.0` count as `foo`, but calls the linker inlined
across objects leave no symbol behind and drop out. GCC LTO objects need `-ffat-lto-objects`,
otherwise the `nm` that clanguru calls finds no symbols in them.

## Code Parsing

Parse C/C++ source code and examine the Abstract Syntax Tree (AST) for debugging and analysis.

### Basic Parsing

```shell
# Parse and print to console
clanguru parse --source-file src/example.c

# Parse and save to file
clanguru parse --source-file src/example.c --output-file parsed_output.txt
```

### Complex Project Parsing

```shell
clanguru parse --source-file src/example.c --compilation-database compile_commands.json
```

**Example**

Here's a simple example of how Clanguru generates documentation:

Given a C file `example.c`:

```c
// This function adds two integers
int add(int a, int b) {
    return a + b;
}

/*
 * This function multiplies two integers
 * and returns the result
 */
int multiply(int a, int b) {
    return a * b;
}
```

Running:

```
clanguru docs --source-file example.c --output-file example.md
```

Will produce `example.md`:

````{code} markdown
# example.c

```{code-block} c
:linenos:
:lineno-start: 1

// This function adds two integers
int add(int a, int b) {
    return a + b;
}

/*
 * This function multiplies two integers
 * and returns the result
 */
int multiply(int a, int b) {
    return a * b;
}
```
````
