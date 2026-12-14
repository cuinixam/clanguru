import json
import os
import time
from pathlib import Path
from textwrap import dedent

import pytest
from py_app_dev.core.exceptions import UserNotificationException

from clanguru.compilation_options_manager import CompilationOptionsManager
from clanguru.cparser import CLangParser, TranslationUnit
from clanguru.doc_generator import (
    CodeContent,
    DocsFormat,
    DocStructure,
    GTestInfo,
    MarkdownFlavour,
    MarkdownFormatter,
    OutputFormatter,
    RSTFormatter,
    Section,
    TextContent,
    TraceContent,
    _detect_gtest,
    _relative_to_source,
    _render_doc_template,
    _split_traces,
    generate_doc_structure,
    generate_documentation,
)
from tests.conftest import get_test_data_file, make_compile_commands


@pytest.fixture
def c_source(tmp_path: Path) -> TranslationUnit:
    file_content = dedent("""\
    /** @docs This is a test function @enddocs */
    int test_function() {
        return 0;
    }

    /**
     * \\docs
     * This is a multi-line
     * function description
     * \\enddocs
     */
    void another_function(int arg) {
        if (arg > 0) {
            // Do something
        }
    }
    """)
    file_path = tmp_path / "test.c"
    file_path.write_text(file_content, newline="\n")
    return CLangParser().load(file_path)


def load_source(tmp_path: Path, name: str, content: str) -> TranslationUnit:
    source = tmp_path / name
    source.write_text(content, newline="\n")
    return CLangParser().load(source)


def test_source_file_renders_functions_in_file_order_below_their_doc_comments(c_source: TranslationUnit) -> None:
    doc_structure = generate_doc_structure(c_source)
    assert doc_structure.title == "test.c"
    assert doc_structure.sections == []
    assert doc_structure.content == [
        TextContent("This is a test function"),
        CodeContent("int test_function() {\n    return 0;\n}", start_line=2),
        TextContent("This is a multi-line\nfunction description"),
        CodeContent("void another_function(int arg) {\n    if (arg > 0) {\n        // Do something\n    }\n}", start_line=12),
    ]


def test_markdown_formatter(c_source: TranslationUnit) -> None:
    doc_structure = generate_doc_structure(c_source, DocsFormat.md)
    formatter = MarkdownFormatter(MarkdownFlavour.Myst)
    output = formatter.format(doc_structure)

    expected_output = dedent("""\
    # test.c

    This is a test function

    ```{code-block} c
    :linenos:
    :lineno-start: 2

    int test_function() {
        return 0;
    }
    ```

    This is a multi-line
    function description

    ```{code-block} c
    :linenos:
    :lineno-start: 12

    void another_function(int arg) {
        if (arg > 0) {
            // Do something
        }
    }
    ```
    """)

    assert output.strip() == expected_output.strip()
    assert formatter.file_extension() == "md"


def test_markdown_formatter_jinja_raw_tags(c_source: TranslationUnit) -> None:
    doc_structure = generate_doc_structure(c_source)
    formatter = MarkdownFormatter(MarkdownFlavour.Myst, jinja_raw_tags=True)
    output = formatter.format(doc_structure)

    expected_output = dedent("""\
    # test.c

    This is a test function

    {% raw %}
    ```{code-block} c
    :linenos:
    :lineno-start: 2

    int test_function() {
        return 0;
    }
    ```
    {% endraw %}

    This is a multi-line
    function description

    {% raw %}
    ```{code-block} c
    :linenos:
    :lineno-start: 12

    void another_function(int arg) {
        if (arg > 0) {
            // Do something
        }
    }
    ```
    {% endraw %}
    """)

    assert output.strip() == expected_output.strip()


def test_rst_formatter_jinja_raw_tags(c_source: TranslationUnit) -> None:
    doc_structure = generate_doc_structure(c_source, DocsFormat.rst)
    formatter = RSTFormatter(jinja_raw_tags=True)
    output = formatter.format(doc_structure)

    expected_output = dedent("""\
    test.c
    ======

    This is a test function

    {% raw %}
    .. code-block:: c
       :linenos:
       :lineno-start: 2

        int test_function() {
            return 0;
        }
    {% endraw %}


    This is a multi-line
    function description

    {% raw %}
    .. code-block:: c
       :linenos:
       :lineno-start: 12

        void another_function(int arg) {
            if (arg > 0) {
                // Do something
            }
        }
    {% endraw %}
    """)

    assert output.strip() == expected_output.strip()


def test_rst_formatter(c_source: TranslationUnit) -> None:
    doc_structure = generate_doc_structure(c_source, DocsFormat.rst)
    formatter = RSTFormatter()
    output = formatter.format(doc_structure)

    expected_output = dedent("""\
    test.c
    ======

    This is a test function

    .. code-block:: c
       :linenos:
       :lineno-start: 2

        int test_function() {
            return 0;
        }


    This is a multi-line
    function description

    .. code-block:: c
       :linenos:
       :lineno-start: 12

        void another_function(int arg) {
            if (arg > 0) {
                // Do something
            }
        }
    """)

    assert output.strip() == expected_output.strip()
    assert formatter.file_extension() == "rst"


DOOR_HEADER = dedent("""\
    /** @docs API of the door module. @enddocs */

    /**
     * @trace Max doors
     * type: impl
     * id: IMPL_MAX
     */
    #define MAX_DOORS 4

    /**
     * @trace Door state
     * type: impl
     * id: IMPL_STATE
     */
    typedef enum { DOOR_OPEN, DOOR_CLOSED } door_state_t;

    #if FEATURE_LOCK
    /**
     * @trace Lock
     * type: impl
     * id: IMPL_LOCK
     */
    typedef struct { int locked; } lock_t;
    #endif

    /**
     * @trace Open door
     * type: impl
     * id: IMPL_OPEN
     */
    void door_open(int door);
    """)


@pytest.mark.parametrize("formatter", [MarkdownFormatter(), MarkdownFormatter(MarkdownFlavour.Myst), RSTFormatter()])
def test_header_renders_in_file_order(tmp_path: Path, formatter: OutputFormatter) -> None:
    header = tmp_path / "api.h"
    header.write_text(DOOR_HEADER, newline="\n")
    compile_db = make_compile_commands(tmp_path, header, [], defines=["FEATURE_LOCK=1"])
    translation_unit = CLangParser().load(header, CompilationOptionsManager(compile_db))
    expected = DocStructure("api.h")
    expected.content = [
        TextContent("API of the door module."),
        TraceContent("impl", "Max doors", {"id": "IMPL_MAX"}),
        CodeContent("#define MAX_DOORS 4", start_line=8),
        TraceContent("impl", "Door state", {"id": "IMPL_STATE"}),
        CodeContent("typedef enum { DOOR_OPEN, DOOR_CLOSED } door_state_t;\n\n#if FEATURE_LOCK", start_line=15),
        TraceContent("impl", "Lock", {"id": "IMPL_LOCK"}),
        CodeContent("typedef struct { int locked; } lock_t;\n#endif", start_line=23),
        TraceContent("impl", "Open door", {"id": "IMPL_OPEN"}),
        CodeContent("void door_open(int door);", start_line=31),
    ]

    output = formatter.format(generate_doc_structure(translation_unit, formatter.docs_format))

    assert output == formatter.format(expected)


def test_doc_comment_lines_are_left_out_and_plain_comments_stay(tmp_path: Path) -> None:
    translation_unit = load_source(tmp_path, "door.c", "/* plain */\n/**\n * @trace Door\n * type: impl\n * id: IMPL_DOOR\n */\nint door;\n")
    assert generate_doc_structure(translation_unit).content == [
        CodeContent("/* plain */", start_line=1),
        TraceContent("impl", "Door", {"id": "IMPL_DOOR"}),
        CodeContent("int door;", start_line=7),
    ]


def test_prototype_trace_is_only_on_the_header_page(tmp_path: Path) -> None:
    header = load_source(tmp_path, "foo.h", "#pragma once\n/**\n * @trace Foo\n * type: impl\n * id: IMPL_FOO\n */\nint foo(void);\n")
    source = load_source(tmp_path, "foo.c", '#include "foo.h"\nint foo(void) { return 0; }\n')
    assert generate_doc_structure(source).content == [CodeContent('#include "foo.h"\nint foo(void) { return 0; }', start_line=1)]
    assert generate_doc_structure(header).content == [
        CodeContent("#pragma once", start_line=1),
        TraceContent("impl", "Foo", {"id": "IMPL_FOO"}),
        CodeContent("int foo(void);", start_line=7),
    ]


FEATURE_SOURCE = "#if FEATURE\n/**\n * @trace Feature\n * type: impl\n * id: IMPL_FEATURE\n */\nint feature;\n#endif\n"


@pytest.mark.parametrize(
    ("defines", "expected"),
    [
        ([], [CodeContent(FEATURE_SOURCE.rstrip("\n"), start_line=1)]),
        (
            ["FEATURE=1"],
            [
                CodeContent("#if FEATURE", start_line=1),
                TraceContent("impl", "Feature", {"id": "IMPL_FEATURE"}),
                CodeContent("int feature;\n#endif", start_line=7),
            ],
        ),
    ],
)
def test_doc_comment_in_inactive_branch_is_plain_code(tmp_path: Path, defines: list[str], expected: list[CodeContent | TraceContent]) -> None:
    source = tmp_path / "feature.c"
    source.write_text(FEATURE_SOURCE, newline="\n")
    compile_db = make_compile_commands(tmp_path, source, [], defines=defines)
    assert generate_doc_structure(CLangParser().load(source, CompilationOptionsManager(compile_db))).content == expected


def test_doc_comment_sharing_a_line_with_code_stays_in_the_code(tmp_path: Path) -> None:
    code = "int x; /**\n * @trace Shared\n * type: impl\n */\n/** @docs Leading @enddocs */ int y;\nint z;"
    translation_unit = load_source(tmp_path, "shared.c", f"{code}\n")
    assert generate_doc_structure(translation_unit).content == [CodeContent(code, start_line=1)]


def test_code_blocks_drop_blank_edge_lines(tmp_path: Path) -> None:
    translation_unit = load_source(tmp_path, "blank.c", "\n\nint a;\n\n/** @docs Between @enddocs */\n    \n\n/** @docs Next @enddocs */\n\nint b;\n\n\n")
    assert generate_doc_structure(translation_unit).content == [
        CodeContent("int a;", start_line=3),
        TextContent("Between"),
        TextContent("Next"),
        CodeContent("int b;", start_line=10),
    ]


def test_comment_with_only_another_formats_tag_leaves_the_code(tmp_path: Path) -> None:
    translation_unit = load_source(tmp_path, "rst_only.c", "/** @rst Rst only @endrst */\nint value;\n")
    assert generate_doc_structure(translation_unit, DocsFormat.md).content == [CodeContent("int value;", start_line=2)]


def test_doc_structure_with_traceability(tmp_path: Path) -> None:
    file_content = dedent("""\
// This is a test function
#define ENABLE_FEATURE 1

#if ENABLE_FEATURE
/**
* @rst
* .. impl:: Function with Traceability
*    :id: SWIMPL_FT-001
*    :implements: SWDD_FT-101
* @endrst
*/
STATIC float function_with_traceability(int a, int b) {
    float result = 0;
    if (a > 0) {
        result = a + b;
    }
    else {
        result = b;
    }
    return result;
}
#endif

// Just some comment
""")
    doc_structure = generate_doc_structure(load_source(tmp_path, "test.c", file_content), DocsFormat.rst)
    assert doc_structure.content == [
        CodeContent("// This is a test function\n#define ENABLE_FEATURE 1\n\n#if ENABLE_FEATURE", start_line=1),
        TextContent(".. impl:: Function with Traceability\n   :id: SWIMPL_FT-001\n   :implements: SWDD_FT-101"),
        CodeContent(
            dedent("""\
            STATIC float function_with_traceability(int a, int b) {
                float result = 0;
                if (a > 0) {
                    result = a + b;
                }
                else {
                    result = b;
                }
                return result;
            }
            #endif

            // Just some comment"""),
            start_line=12,
        ),
    ]


def test_doc_structure_for_gtest_files(tmp_path: Path, gtest_include_path: Path) -> None:
    source_file = get_test_data_file("test_gtest.cc")
    expected_output = get_test_data_file("test_gtest.cc.md").read_text()
    compile_db = make_compile_commands(tmp_path, source_file, [gtest_include_path])
    translation_unit = CLangParser().load(source_file, CompilationOptionsManager(compile_db))

    output_file = tmp_path / "test_gtest.cc.md"
    generate_documentation(translation_unit, MarkdownFormatter(MarkdownFlavour.Myst), output_file)

    assert output_file.read_text() == expected_output


def test_doc_structure_follows_the_branches_of_a_system_include(tmp_path: Path) -> None:
    system_dir = tmp_path / "system"
    system_dir.mkdir()
    (system_dir / "product_features.h").write_text("#define FEATURE 1\n", newline="\n")
    source_file = tmp_path / "source.c"
    source_file.write_text(
        "#include <product_features.h>\n#ifdef FEATURE\n/** @docs With feature @enddocs */\nint with_feature(void) { return 1; }\n"
        "#else\n/** @docs Without feature @enddocs */\nint without_feature(void) { return 0; }\n#endif\n",
        newline="\n",
    )
    compile_db = tmp_path / "compile_commands.json"
    compile_db.write_text(json.dumps([{"directory": str(tmp_path), "file": str(source_file), "command": f"gcc -isystem {system_dir} -c {source_file}"}]))

    doc_structure = generate_doc_structure(CLangParser().load(source_file, CompilationOptionsManager(compile_db)))

    assert [content for content in doc_structure.content if isinstance(content, TextContent)] == [TextContent("With feature")]


def test_generate_documentation(c_source: TranslationUnit, tmp_path: Path) -> None:
    md_file = tmp_path / "test.md"
    generate_documentation(c_source, formatter=MarkdownFormatter(), output_file=md_file)
    assert md_file.exists()
    md_content = md_file.read_text()
    assert "# test.c" in md_content


def test_end_to_end_c_source_to_markdown_file(tmp_path: Path) -> None:
    """
    End-to-end: parse a .c file, generate a .md file, and verify its exact content.

    Uses `@docs` (generic) and `@md` (format-specific) tagged blocks between `/* START DOCS */`
    and `/* END DOCS */` markers. An `@rst` block renders nothing when generating markdown.
    """
    c_file = tmp_path / "generated.c"
    c_file.write_text(
        dedent("""\
        /* START DOCS */
        /** @docs
         *   Adds two integers and returns the result.
         * @enddocs
         */
        /**
         * The following block is tagged with @md, so it should also be included in the output.
         * @md
         * **Note:** overflow is not checked.
         * @endmd
         */
        /**
         * This comment is tagged only for rst.
         * @rst
         * .. impl:: Sum Implementation
         *    :id: IMPL-SUM-001
         * @endrst
         */
        /* END DOCS */
        int sum(int a, int b) {
            /* START CODE */
            return a + b;
            /* END CODE */
        }
        """),
        newline="\n",
    )
    tu = CLangParser().load(c_file)

    md_file = tmp_path / "generated.md"
    generate_documentation(tu, formatter=MarkdownFormatter(MarkdownFlavour.Myst), output_file=md_file)

    expected = dedent("""\
        # generated.c

        ```{code-block} c
        :linenos:
        :lineno-start: 1

        /* START DOCS */
        ```

        Adds two integers and returns the result.

        **Note:** overflow is not checked.

        ```{code-block} c
        :linenos:
        :lineno-start: 19

        /* END DOCS */
        int sum(int a, int b) {
            /* START CODE */
            return a + b;
            /* END CODE */
        }
        ```
        """)
    assert md_file.read_text() == expected


def test_generated_code_with_multiple_tagged_doc_blocks(tmp_path: Path) -> None:
    file_content = dedent("""\
    /* START DOCS */
    /** @docs
     *   This function does something important.
     * @enddocs
     */
    /** @rst
     * .. impl:: MyCompMain Implementation
     *    :id: IMPL-001
     * @endrst
     */
    /* END DOCS */
    void MyCompMain() {
        /* START CODE */
        /* END CODE */
    }
    """)
    tu = load_source(tmp_path, "generated.c", file_content)

    func = next(f for f in CLangParser.get_functions(tu) if f.name == "MyCompMain")
    assert len(func.description_tokens) == 4

    assert generate_doc_structure(tu, DocsFormat.rst).content == [
        CodeContent("/* START DOCS */", start_line=1),
        TextContent("This function does something important."),
        TextContent(".. impl:: MyCompMain Implementation\n   :id: IMPL-001"),
        CodeContent("/* END DOCS */\nvoid MyCompMain() {\n    /* START CODE */\n    /* END CODE */\n}", start_line=11),
    ]


def test_crlf_file_renders_like_the_lf_file(tmp_path: Path) -> None:
    lf_content = "/**\n * @docs Sample\n * function\n * @enddocs\n */\nint sample() {\n    int x = 1;\n    return x;\n}\n"
    lf_file = tmp_path / "sample_lf.c"
    crlf_file = tmp_path / "sample_crlf.c"
    lf_file.write_bytes(lf_content.encode("utf-8"))
    crlf_file.write_bytes(lf_content.replace("\n", "\r\n").encode("utf-8"))
    code = CodeContent("int sample() {\n    int x = 1;\n    return x;\n}", start_line=6)
    expected = [TextContent("Sample\nfunction"), code]

    for file in (lf_file, crlf_file):
        translation_unit = CLangParser().load(file)
        assert {f.name: f for f in CLangParser.get_functions(translation_unit)}["sample"].body.content == code.code
        assert generate_doc_structure(translation_unit).content == expected


def test_bom_file_renders_like_the_file_without_bom(tmp_path: Path) -> None:
    content = "/**\n * @docs Sample\n * @enddocs\n */\nint sample() {\n    return 1;\n}\n"
    plain_file = tmp_path / "sample_plain.c"
    bom_file = tmp_path / "sample_bom.c"
    plain_file.write_bytes(content.encode("utf-8"))
    bom_file.write_bytes(b"\xef\xbb\xbf" + content.encode("utf-8"))
    expected = [TextContent("Sample"), CodeContent("int sample() {\n    return 1;\n}", start_line=5)]

    for file in (plain_file, bom_file):
        assert generate_doc_structure(CLangParser().load(file)).content == expected


def test_crlf_line_endings_function_comment_extraction(tmp_path: Path) -> None:
    """
    Regression test: ensure CRLF line endings in function comments are normalized.

    We create two identical source files with multi-line comments differing only by
    newline style (LF vs CRLF) and confirm the extracted comment content is identical
    and uses normalized LF line endings.
    """
    lf_content = dedent("""\
        /*! This function does something important
         * @param value The input value
         * @return The result
         */
        int test_function(int value) {
            int result = value * 2;
            return result;
        }""")

    crlf_content = lf_content.replace("\n", "\r\n")

    lf_file = tmp_path / "sample_lf.c"
    crlf_file = tmp_path / "sample_crlf.c"

    lf_file.write_bytes(lf_content.encode("utf-8"))
    crlf_file.write_bytes(crlf_content.encode("utf-8"))

    parser = CLangParser()
    tu_lf = parser.load(lf_file)
    tu_crlf = parser.load(crlf_file)

    func_lf = {f.name: f for f in CLangParser.get_functions(tu_lf)}["test_function"]
    func_crlf = {f.name: f for f in CLangParser.get_functions(tu_crlf)}["test_function"]

    expected_description = "This function does something important\n@param value The input value\n@return The result"

    assert func_lf.description == expected_description
    assert func_crlf.description == expected_description
    assert func_lf.description == func_crlf.description


def test_markdown_formatter_format_table() -> None:
    formatter = MarkdownFormatter()
    headers = ["Name", "Age"]
    rows = [["Alice", "30"], ["Bob", "25"]]
    table = formatter.format_table(headers, rows)
    expected = dedent("""\
    | Name | Age |
    | --- | --- |
    | Alice | 30 |
    | Bob | 25 |
    """)
    assert table == expected


def test_rst_formatter_format_table() -> None:
    formatter = RSTFormatter()
    headers = ["Name", "Age"]
    rows = [["Alice", "30"], ["Bob", "25"], ["Very Very Long Name", "1000"]]
    table = formatter.format_table(headers, rows)
    expected = dedent("""\
    +---------------------+------+
    | Name                | Age  |
    +=====================+======+
    | Alice               | 30   |
    +---------------------+------+
    | Bob                 | 25   |
    +---------------------+------+
    | Very Very Long Name | 1000 |
    +---------------------+------+
    """)
    assert table == expected


@pytest.mark.parametrize(
    ("formatter", "title", "expected"),
    [
        (RSTFormatter(), "Debounce door switch", ".. impl:: Debounce door switch\n   :id: IMPL_1\n   :links: REQ_1\n"),
        (RSTFormatter(), "", ".. impl::\n   :id: IMPL_1\n   :links: REQ_1\n"),
        (MarkdownFormatter(MarkdownFlavour.Myst), "Debounce door switch", "```{impl} Debounce door switch\n:id: IMPL_1\n:links: REQ_1\n```\n"),
        (MarkdownFormatter(MarkdownFlavour.Raw), "Debounce door switch", "```{impl} Debounce door switch\n:id: IMPL_1\n:links: REQ_1\n```\n"),
        (MarkdownFormatter(MarkdownFlavour.Myst), "", "```{impl}\n:id: IMPL_1\n:links: REQ_1\n```\n"),
    ],
)
def test_formatters_render_trace(formatter: OutputFormatter, title: str, expected: str) -> None:
    section = Section("Functions")
    section.add_content(TraceContent("impl", title, {"id": "IMPL_1", "links": "REQ_1"}))
    doc = DocStructure("Doc")
    doc.add_section(section)

    assert expected in formatter.format(doc)


@pytest.mark.parametrize(
    ("body_code", "expected"),
    [
        ("TEST(suite, case)", GTestInfo(suite="suite", case="case")),
        ("TEST_P(Fx, Runs)", GTestInfo(suite="Fx", case="Runs")),
        ("TEST_F(MyFix, doesThing)", GTestInfo(suite="MyFix", case="doesThing")),
        ("TYPED_TEST(TypeSuite, IsInstantiated)", GTestInfo(suite="TypeSuite", case="IsInstantiated")),
        ("TYPED_TEST_P(TypeSuite, FancyCase)", GTestInfo(suite="TypeSuite", case="FancyCase")),
        ("  TEST ( padded , name )\n{ }", GTestInfo(suite="padded", case="name")),
        ("int regular_function() { return 0; }", None),
        ("struct NotATest {};", None),
        ("// note\nTEST(suite, case)", GTestInfo(suite="suite", case="case")),
        ("/* a\n   b */\n  TEST_F(Fx, Runs)", GTestInfo(suite="Fx", case="Runs")),
        ("// note\nint f();\nTEST(suite, case)", None),
        ("/* helper */\nstatic int c = 0; /* note */\nTEST(S, N)", None),
        ("/* a */\n#include <x.h>\n/* b */\nTEST(S, N)", None),
    ],
)
def test_detect_gtest(body_code: str, expected: GTestInfo | None) -> None:
    assert _detect_gtest(body_code) == expected


def test_detect_gtest_is_fast_on_many_comment_lines_with_urls() -> None:
    body_code = "// see http://example.org\n" * 24 + "int f(void);"
    start = time.perf_counter()
    assert _detect_gtest(body_code) is None
    assert time.perf_counter() - start < 1.0


def test_gtest_info_dotted_name() -> None:
    assert GTestInfo(suite="power_signal", case="stays_off").test == "power_signal.stays_off"


@pytest.mark.parametrize(
    ("content", "gtest", "expected"),
    [
        ("no placeholders here", None, "no placeholders here"),
        ("no placeholders here", GTestInfo("s", "c"), "no placeholders here"),
        ("{{ gtest.suite }}.{{ gtest.case }}", GTestInfo("lc", "stays_off"), "lc.stays_off"),
        ("{{ gtest.test }}", GTestInfo("lc", "stays_off"), "lc.stays_off"),
        ("Prefix/{{ gtest.test }}/*", GTestInfo("BP", "calc"), "Prefix/BP.calc/*"),
    ],
)
def test_render_doc_template_success(content: str, gtest: GTestInfo | None, expected: str) -> None:
    assert _render_doc_template(content, "decl", gtest) == expected


def test_render_doc_template_undefined_on_non_gtest_raises() -> None:
    with pytest.raises(UserNotificationException, match="decl_name"):
        _render_doc_template("{{ gtest.test }}", "decl_name", None)


def test_render_doc_template_bad_syntax_raises() -> None:
    with pytest.raises(UserNotificationException, match="broken_decl"):
        _render_doc_template("{{ gtest.test", "broken_decl", GTestInfo("s", "c"))


def test_template_expansion_through_doc_structure(tmp_path: Path) -> None:
    body = dedent("""\
    #define TEST(s, n) class s##_##n {}
    /**
     * @rst
     * .. test:: {{ gtest.test }}
     *    :id: TS-001
     * @endrst
     */
    TEST(my_suite, my_case)
    """)
    doc = generate_doc_structure(load_source(tmp_path, "gt.cc", body), DocsFormat.rst)
    assert doc.content == [
        CodeContent("#define TEST(s, n) class s##_##n {}", start_line=1),
        TextContent(".. test:: my_suite.my_case\n   :id: TS-001"),
        CodeContent("TEST(my_suite, my_case)", start_line=8),
    ]


def test_multiple_doc_blocks_in_single_comment(tmp_path: Path) -> None:
    file_content = dedent("""\
    /**
     * @docs
     * First block.
     * @enddocs
     *
     * @md
     * Second block.
     * @endmd
     *
     * @docs
     * Third block.
     * @enddocs
     */
    void my_flexible_function() {
    }
    """)
    doc = generate_doc_structure(load_source(tmp_path, "flexible.c", file_content), DocsFormat.md)
    assert doc.content == [
        TextContent("First block."),
        TextContent("Second block."),
        TextContent("Third block."),
        CodeContent("void my_flexible_function() {\n}", start_line=14),
    ]


def test_traces_are_extracted_in_source_order(tmp_path: Path) -> None:
    file_content = dedent("""\
        /**
         * Ignored prose.
         *
         * @trace Standalone
         * type: impl
         * id: IMPL_1
         * implements: A,
         *     B
         *
         * More ignored prose.
         *
         * @docs
         * Intro.
         * \\trace Inside
         * type: spec
         *
         * Outro.
         * @enddocs
         *
         * @rst
         * @trace Rst only
         * type: impl
         * @endrst
         */
        void traced() {
        }
        """)
    doc = generate_doc_structure(load_source(tmp_path, "traces.c", file_content), DocsFormat.md)
    assert doc.content == [
        TraceContent("impl", "Standalone", {"id": "IMPL_1", "implements": "A, B"}),
        TextContent("Intro."),
        TraceContent("spec", "Inside", {}),
        TextContent("Outro."),
        CodeContent("void traced() {\n}", start_line=25),
    ]


def test_trace_title_is_rendered_with_jinja(tmp_path: Path) -> None:
    file_content = dedent("""\
        #define TEST(s, n) class s##_##n {}
        /**
         * @trace {{ gtest.test }}
         * type: test
         */
        TEST(my_suite, my_case)
        """)
    doc = generate_doc_structure(load_source(tmp_path, "gt.cc", file_content), DocsFormat.md)
    assert [content for content in doc.content if isinstance(content, TraceContent)] == [TraceContent("test", "my_suite.my_case", {})]


@pytest.mark.parametrize(
    "trace_lines",
    ["Title\nid: X", "Title\ntype: impl\nnot a key value line", "Title\n  stray: continuation\ntype: impl"],
)
def test_malformed_trace_raises_with_declaration_name(trace_lines: str) -> None:
    with pytest.raises(UserNotificationException, match="decl_name"):
        _split_traces(f"@trace {trace_lines}", "decl_name")


def test_generate_documentation_utf8_encoding(tmp_path: Path) -> None:
    c_file = tmp_path / "utf8.c"
    c_file.write_text(
        dedent("""\
        /** @docs Stra\u00dfe \u00fcber Br\u00fccke @enddocs */
        void utf8_func() {}
        """),
        encoding="utf-8",
        newline="\n",
    )
    tu = CLangParser().load(c_file)
    output = tmp_path / "utf8.md"
    generate_documentation(tu, formatter=MarkdownFormatter(MarkdownFlavour.Myst), output_file=output)

    content = output.read_bytes().decode("utf-8")
    assert "Stra\u00dfe \u00fcber Br\u00fccke" in content


@pytest.mark.parametrize(
    ("formatter", "title_line"),
    [(MarkdownFormatter(), "# Doc"), (RSTFormatter(), "Doc\n==="), (MarkdownFormatter(MarkdownFlavour.Myst), "# Doc")],
)
def test_formatters_render_document_content_between_title_and_sections(formatter: OutputFormatter, title_line: str) -> None:
    doc = DocStructure("Doc")
    doc.content.append(TextContent("Free intro."))
    doc.add_section(Section("Functions"))

    output = formatter.format(doc)

    assert output.index(title_line) < output.index("Free intro.") < output.index("Functions")


def test_doc_comments_of_the_file_render_where_they_stand(tmp_path: Path) -> None:
    (tmp_path / "dep.h").write_text("/** @docs Header text @enddocs */\nvoid dep(void) {}\n", newline="\n")
    file_content = dedent("""\
        /** @docs File header @enddocs */
        #include "dep.h"

        /** @docs About the variable @enddocs */
        int global_value;

        /** @docs Own block @enddocs */
        void func(void) {
            /** @docs Inside function @enddocs */
        }

        struct data {
            /** @docs Inside struct @enddocs */
            int field;
        };
        """)
    doc = generate_doc_structure(load_source(tmp_path, "free.c", file_content), DocsFormat.md)
    assert doc.content == [
        TextContent("File header"),
        CodeContent('#include "dep.h"', start_line=2),
        TextContent("About the variable"),
        CodeContent("int global_value;", start_line=5),
        TextContent("Own block"),
        CodeContent("void func(void) {", start_line=8),
        TextContent("Inside function"),
        CodeContent("}\n\nstruct data {", start_line=10),
        TextContent("Inside struct"),
        CodeContent("    int field;\n};", start_line=14),
    ]


def test_malformed_trace_raises_with_file_name_and_line(tmp_path: Path) -> None:
    translation_unit = load_source(tmp_path, "bad_free.c", "int pad;\n/** @trace Title\n * id: X\n */\nint value;\n")
    with pytest.raises(UserNotificationException, match=r"'bad_free\.c:2'"):
        generate_doc_structure(translation_unit, DocsFormat.md)


def test_relative_to_source_falls_back_to_the_absolute_path_on_another_drive(monkeypatch: pytest.MonkeyPatch) -> None:
    def relpath_on_another_drive(path: str, start: str) -> str:
        raise ValueError(f"path is on mount 'D:', start on mount 'C:': {path}, {start}")

    monkeypatch.setattr(os.path, "relpath", relpath_on_another_drive)
    assert _relative_to_source("D:/sdk/inc/foo.h", Path("C:/project/src")) == "D:/sdk/inc/foo.h"


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        ("0", [CodeContent("#if 0\n/** @docs Variant text @enddocs */\nint value;\n#endif", start_line=1)]),
        ("1", [CodeContent("#if 1", start_line=1), TextContent("Variant text"), CodeContent("int value;\n#endif", start_line=3)]),
    ],
)
def test_doc_comments_in_skipped_code_stay_in_the_code(tmp_path: Path, condition: str, expected: list[CodeContent | TextContent]) -> None:
    translation_unit = load_source(tmp_path, "skipped.c", f"#if {condition}\n/** @docs Variant text @enddocs */\nint value;\n#endif\n")
    assert generate_doc_structure(translation_unit, DocsFormat.md).content == expected


def test_skipped_ranges_of_headers_are_not_read(tmp_path: Path) -> None:
    (tmp_path / "skips.h").write_text("#if 0\n#endif\n" * 500, newline="\n")
    code = '#include "skips.h"\n#if 0\n/** @docs Variant text @enddocs */\n#endif'
    translation_unit = load_source(tmp_path, "skipped.c", f"{code}\n")
    assert len(CLangParser.get_skipped_ranges(translation_unit)) == 1
    assert generate_doc_structure(translation_unit, DocsFormat.md).content == [CodeContent(code, start_line=1)]


@pytest.mark.parametrize(
    ("code", "location"),
    [
        ("#define FEATURE\n/** @docs {{ gtest.test }} @enddocs */\n#ifdef FEATURE\nTEST(suite, name);\n#endif\n", "gt.cc:3"),
        ("/** @docs {{ gtest.test }} @enddocs */\nint helper;\nTEST(suite, name);\n", "gt.cc:2"),
        ("/** @docs {{ gtest.test }} @enddocs */\nvoid func(void) {}\n", "gt.cc:2"),
    ],
)
def test_gtest_block_without_test_raises_with_line_and_hint(tmp_path: Path, code: str, location: str) -> None:
    translation_unit = load_source(tmp_path, "gt.cc", f"#define TEST(s, n) class s##_##n {{}}\n{code}")
    with pytest.raises(UserNotificationException, match=f"'{location}'.*directly above"):
        generate_doc_structure(translation_unit, DocsFormat.md)


@pytest.mark.parametrize("docs_format", [DocsFormat.md, DocsFormat.myst])
def test_source_link_precedes_each_code_block(tmp_path: Path, docs_format: DocsFormat) -> None:
    source = tmp_path / "src" / "foo.c"
    source.parent.mkdir()
    source.write_text("int pad;\n/** @docs Foo @enddocs */\nint foo(void) { return 0; }\n\n/** @docs Bar @enddocs */\nvoid bar(void) {}\n", newline="\n")
    doc = generate_doc_structure(CLangParser().load(source), docs_format, source_links=True, project_root=tmp_path)
    assert doc.content == [
        TextContent("[src/foo.c:1](source:src/foo.c#1)"),
        CodeContent("int pad;", start_line=1),
        TextContent("Foo"),
        TextContent("[src/foo.c:3](source:src/foo.c#3)"),
        CodeContent("int foo(void) { return 0; }", start_line=3),
        TextContent("Bar"),
        TextContent("[src/foo.c:6](source:src/foo.c#6)"),
        CodeContent("void bar(void) {}", start_line=6),
    ]


def test_source_link_path_is_relative_to_the_project_root_for_a_relative_source_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "foo.c").write_text("void foo(void) {}\n", newline="\n")
    monkeypatch.chdir(tmp_path)
    doc = generate_doc_structure(CLangParser().load(Path("src/foo.c")), DocsFormat.md, source_links=True, project_root=Path("."))
    assert doc.content == [TextContent("[src/foo.c:1](source:src/foo.c#1)"), CodeContent("void foo(void) {}", start_line=1)]


def test_source_link_path_is_absolute_without_project_root(tmp_path: Path) -> None:
    source = tmp_path / "foo.c"
    source.write_text("void foo(void) {}\n", newline="\n")
    path = source.resolve().as_posix()
    doc = generate_doc_structure(CLangParser().load(source), DocsFormat.md, source_links=True)
    assert doc.content == [TextContent(f"[{path}:1](source:{path}#1)"), CodeContent("void foo(void) {}", start_line=1)]


def test_source_links_are_refused_for_rst(tmp_path: Path) -> None:
    source = tmp_path / "foo.c"
    source.write_text("void foo(void) {}\n", newline="\n")
    with pytest.raises(UserNotificationException, match="rst"):
        generate_doc_structure(CLangParser().load(source), DocsFormat.rst, source_links=True)


@pytest.mark.parametrize("flavour", [MarkdownFlavour.Raw, MarkdownFlavour.Myst])
def test_markdown_output_puts_the_source_link_before_the_code_block(tmp_path: Path, flavour: MarkdownFlavour) -> None:
    source = tmp_path / "foo.c"
    source.write_text("void foo(void) {}\n", newline="\n")
    output_file = tmp_path / "out.md"
    generate_documentation(CLangParser().load(source), MarkdownFormatter(flavour), output_file, source_links=True, project_root=tmp_path)
    output = output_file.read_text(encoding="utf-8")
    assert output.index("[foo.c:1](source:foo.c#1)") < output.index("```")


def test_output_without_source_links_is_unchanged(tmp_path: Path) -> None:
    source = tmp_path / "foo.c"
    source.write_text("/** @docs Foo @enddocs */\nvoid foo(void) {}\n", newline="\n")
    translation_unit = CLangParser().load(source)
    default_file = tmp_path / "default.md"
    disabled_file = tmp_path / "disabled.md"
    generate_documentation(translation_unit, MarkdownFormatter(), default_file)
    generate_documentation(translation_unit, MarkdownFormatter(), disabled_file, source_links=False, project_root=tmp_path)
    assert default_file.read_text(encoding="utf-8") == disabled_file.read_text(encoding="utf-8")
    assert "source:" not in default_file.read_text(encoding="utf-8")
