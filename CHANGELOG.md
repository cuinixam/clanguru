# Changelog

## v0.28.0 (2026-12-17)

### Features

- Keep only the symbols linked into the elf file (clg-002) ([`f4082c1`](https://github.com/cuinixam/clanguru/commit/f4082c1e1001aafa694196c4233ce91756ec0872))

## v0.27.0 (2026-12-15)

### Features

- Render a source file as it is, with only active doc comments as text and trace items (clg-020) ([`46b6e0a`](https://github.com/cuinixam/clanguru/commit/46b6e0a52bc72c24b7a06d5ddd8045fbf9a93fbb))

## v0.26.0 (2026-11-24)

### Features

- Generate python bindings and mocks; the parser asks the compiler for system headers (clg-019) ([`d24c03d`](https://github.com/cuinixam/clanguru/commit/d24c03d5dee8fb0672876b56e243e1560b239ffa))

### Documentation

- Add clg-019 to generate python bindings and mocks for c code ([`81ff7de`](https://github.com/cuinixam/clanguru/commit/81ff7de1c1a06bfe91c2a5594f41e3052efec351))

## v0.25.0 (2026-11-22)

### Features

- Put the source link before the code block (clg-018) ([`9de4d23`](https://github.com/cuinixam/clanguru/commit/9de4d2337b18f111dbc4f479f41e2856a0615358))

### Documentation

- Add clg-017 ([`5440d65`](https://github.com/cuinixam/clanguru/commit/5440d65a65235597ddc62636a5af3886b1b7e4ae))

## v0.24.0 (2026-11-18)

### Documentation

- Close clg-016 ([`8a043c7`](https://github.com/cuinixam/clanguru/commit/8a043c799bbef0bdd0b1d716dfc3c22af3793825))
- Pull clg-016 ([`fc7a74a`](https://github.com/cuinixam/clanguru/commit/fc7a74a08a2722b74b755c31268f3d50d37c7c47))
- Add clg-016 source links in the generated docs ([`98bc2aa`](https://github.com/cuinixam/clanguru/commit/98bc2aad7ea23c7b3a4c13c9e5cee3dccf23e8a7))
- Describe the new backlog item format in agents.md ([`a1c0fef`](https://github.com/cuinixam/clanguru/commit/a1c0feff9fdf355629c8e1a235ac8d8babbdc52c))
- Migrate to the new item format and drop clg-001 ([`2c3b748`](https://github.com/cuinixam/clanguru/commit/2c3b74853880b8a00055ec2268288fedacbf3152))

### Features

- Add source links to the generated docs (clg-016) ([`028c612`](https://github.com/cuinixam/clanguru/commit/028c6129e386fd3aae70940c56beee9157021eef))

## v0.23.2 (2026-11-06)

### Bug fixes

- Find the cross nm next to a .exe compiler ([`1ce6f78`](https://github.com/cuinixam/clanguru/commit/1ce6f785f062d0125b4381219d083f1ad2ab18b9))

### Documentation

- Add clg-012, clg-013 and clg-014 ([`3213f32`](https://github.com/cuinixam/clanguru/commit/3213f32543a7f50d73948b7df712f4554c5a49bf))

## v0.23.1 (2026-11-03)

### Bug fixes

- Read only the skipped ranges of the source file (clg-011) ([`818e800`](https://github.com/cuinixam/clanguru/commit/818e800c5468ccddb89c296a233f04a77223b5e9))

## v0.23.0 (2026-11-03)

### Features

- Read doc blocks above the function declaration in the header ([`6b02d71`](https://github.com/cuinixam/clanguru/commit/6b02d71c7d44348e497022633092b0f4de84748d))

### Documentation

- Add clg-010 ([`94f9fc0`](https://github.com/cuinixam/clanguru/commit/94f9fc0a69ed054e1cfbd0f8862807f85ddbb8ba))
- Add clg-008 ([`bbffe2c`](https://github.com/cuinixam/clanguru/commit/bbffe2cf38cff22704c2f52a88d07872bfd7416a))

### Build system

- Upgrade uv-pre-commit to 0.13.6 ([`b96da81`](https://github.com/cuinixam/clanguru/commit/b96da8105d6287e2e45a838658b678148646a319))

## v0.22.0 (2026-10-29)

### Bug fixes

- Name the line and hint the fix for a gtest block without a test ([`8228f3a`](https://github.com/cuinixam/clanguru/commit/8228f3a05c40b8f7f93ecbf74bd840c89987d863))
- Ignore @docs blocks in preprocessor-skipped code ([`d9ad9e8`](https://github.com/cuinixam/clanguru/commit/d9ad9e8c01dce4e06699d00931acb1129f12dab6))

### Features

- Emit @docs blocks from any file-level comment ([`6c68fce`](https://github.com/cuinixam/clanguru/commit/6c68fcecbebabeb71cca1c1cdea503a76f2016b7))
- Add format-neutral @trace blocks for sphinx-needs items ([`48b0c45`](https://github.com/cuinixam/clanguru/commit/48b0c45d0147beabe0494e98821d4bb2a6bb2612))

### Documentation

- Refine clg-007 into file-level doc blocks ([`379468a`](https://github.com/cuinixam/clanguru/commit/379468a4dd006756c2cfc2bc550ae3250f75ae19))
- Add decisions and tasks to clg-006 ([`ca9c579`](https://github.com/cuinixam/clanguru/commit/ca9c579c7f2bcbad5fc90824abb4b4903803ba1c))
- Refine clg-006 into a format-neutral trace block ([`674becf`](https://github.com/cuinixam/clanguru/commit/674becf41f101a3af679e4373527e929cd82c485))
- Close clg-003 as won't do ([`b8f7862`](https://github.com/cuinixam/clanguru/commit/b8f7862a578514fb5bcb998176f3920ba8d92dcc))
- Start clg-002 ([`f04da8c`](https://github.com/cuinixam/clanguru/commit/f04da8ccb78a51b11731b9272a6c0c5e87613a9e))
- Add backlog for open work ([`8c3d895`](https://github.com/cuinixam/clanguru/commit/8c3d895588b791f507b0be852d6364828430e994))

## v0.21.2 (2026-10-12)

### Bug fixes

- Dry run release does not work for fork pull requests ([`d8632c9`](https://github.com/cuinixam/clanguru/commit/d8632c9fa8880180ce6642fcb068b2adbb9520be))
- Split compilation database command strings with shell quoting rules ([`2ab1e06`](https://github.com/cuinixam/clanguru/commit/2ab1e06e22d0722fb0bac8d773de4e12908ecc71))

## v0.21.1 (2026-10-12)

### Bug fixes

- Keep every preprocessor option of the compile command ([`832f3ca`](https://github.com/cuinixam/clanguru/commit/832f3ca718b445c1d4e13a01cbab9aeed0b37970))
- Document only the declarations of the source file itself ([`183b688`](https://github.com/cuinixam/clanguru/commit/183b68802ea52257358cac91e3404fabb3e7e84b))

## v0.21.0 (2026-09-09)

### Features

- Try to find the correct nm executor for the compiler ([`9898e83`](https://github.com/cuinixam/clanguru/commit/9898e835f34eb84c52d1f5233f8f7c9c86f7d6a0))

## v0.20.0 (2026-05-08)

### Features

- Use token caching to drastically reduce parsing times ([`b952172`](https://github.com/cuinixam/clanguru/commit/b95217279df25a0bf7659f993c09a25b4ab2cc64))

## v0.19.0 (2026-05-06)

### Features

- Add option to generate jinja raw tags for code blocks ([`b458c7c`](https://github.com/cuinixam/clanguru/commit/b458c7c9ce3257c75de571129c31c7d02dc9817b))

## v0.18.0 (2026-04-24)

### Features

- Support placeholders for source code docs ([`1a0c3a9`](https://github.com/cuinixam/clanguru/commit/1a0c3a9a5f351c643659ed676615525207ef1264))

## v0.17.0 (2026-04-18)

### Features

- Support docs tags in source file comments ([`395176f`](https://github.com/cuinixam/clanguru/commit/395176ff343b53f0691b0a0e2dfa769c82525c35))

## v0.16.2 (2026-04-17)

### Bug fixes

- Parsing fails because of invalid options from compile commands file ([`4eab9cf`](https://github.com/cuinixam/clanguru/commit/4eab9cfb10d5a46692bc1f8ffc1fe5254ca26bbb))

## v0.16.1 (2026-03-21)

### Documentation

- Add instructions for ai agents ([`8683db1`](https://github.com/cuinixam/clanguru/commit/8683db1b2c844f94749840f6f4560460bffb4d23))

### Bug fixes

- Global symbols are not found in mac os ([`96aa83f`](https://github.com/cuinixam/clanguru/commit/96aa83f221655d8d04ff4da3ee3539be827ad37e))

## v0.16.0 (2026-01-29)

### Build system

- Fix semantic release versioning ([`23230ca`](https://github.com/cuinixam/clanguru/commit/23230cae9dc31bbd4ad0df876485a7f685cac08c))

### Bug fixes

- Directory filter not shown properly when selecting nodes ([`d007e39`](https://github.com/cuinixam/clanguru/commit/d007e3989d737328b8cebd9c3ed1d4271980a859))

### Features

- Add help for the object analyzer report ([`3c3ef49`](https://github.com/cuinixam/clanguru/commit/3c3ef4904bedc90c153dd8a69039fe5d38ccaf7b))
- Select nodes and edges ([`0bbbff9`](https://github.com/cuinixam/clanguru/commit/0bbbff97e39303c2e5d45714c90228b1e2f42c3d))
- Double click on nodes highlights filter ([`0bbbff9`](https://github.com/cuinixam/clanguru/commit/0bbbff97e39303c2e5d45714c90228b1e2f42c3d))
- Add directory filter for object analyzer ([`2ced0cc`](https://github.com/cuinixam/clanguru/commit/2ced0cc83a401ba4e76ff7a947a980c179371e3f))

## v0.15.0 (2025-10-14)

### Features

- Add search field to html report ([`38f93ca`](https://github.com/cuinixam/clanguru/commit/38f93ca420800cc6559e431f1e5ed45280427f55))

## v0.14.0 (2025-10-14)

### Features

- Add option to exclude irrelevant objects ([`22cccda`](https://github.com/cuinixam/clanguru/commit/22cccdab6beac525a1c27a2f1fd3080524f55644))
- Display source files in the object analysis html report ([`2d4c27d`](https://github.com/cuinixam/clanguru/commit/2d4c27d9a2c5f48a2abe4ed3bb34a4749ee1ef24))

## v0.13.1 (2025-10-02)

### Bug fixes

- Same symbols are mocked multiple times ([`a31c50f`](https://github.com/cuinixam/clanguru/commit/a31c50f17ed2462ef2158e7970bd6dff9858897a))

## v0.13.0 (2025-09-25)

### Features

- Add option to exclude symbols for object analysis report ([`b210312`](https://github.com/cuinixam/clanguru/commit/b2103123453b626e3111184ac2347960b0186506))
- Add option to disable objects traceability matrix ([`0dcec99`](https://github.com/cuinixam/clanguru/commit/0dcec9960be79fa452933affe1c93d273db455fc))

## v0.12.5 (2025-09-15)

### Bug fixes

- Links in pypi are wrong ([`4f962df`](https://github.com/cuinixam/clanguru/commit/4f962df315e212d087c1c0877a5d5cf1d72733e4))

## v0.12.4 (2025-09-15)

### Bug fixes

- Pyyaml dependency is missing ([`2111a97`](https://github.com/cuinixam/clanguru/commit/2111a970d894b3303fdd338d966a47f0f179cbd3))

## v0.12.3 (2025-09-12)

### Bug fixes

- No code block generated for classes sections ([`e992f26`](https://github.com/cuinixam/clanguru/commit/e992f2687f1fc84d312f1a0cf82ff27e1ba98802))

## v0.12.2 (2025-09-07)

### Bug fixes

- Wrong comment allocated to class declaration ([`23b9532`](https://github.com/cuinixam/clanguru/commit/23b9532f25f4f13f48aa0674bef58365fdd04f6f))

## v0.12.1 (2025-09-07)

### Bug fixes

- Comments are not correct if the source has windows newlines ([`0fd676f`](https://github.com/cuinixam/clanguru/commit/0fd676fc07ea149b86c3de2ca87472af815df3a0))

## v0.12.0 (2025-09-07)

### Features

- Show error message when file can not be parsed ([`970efbf`](https://github.com/cuinixam/clanguru/commit/970efbf75afb4e98ae92d2f5589d007289c8fd7b))

## v0.11.0 (2025-09-07)

### Features

- Get code block location in source file ([`53541e9`](https://github.com/cuinixam/clanguru/commit/53541e9bb4bf4927d6b2aed82ca2d938930bc62f))

## v0.10.0 (2025-09-07)

### Bug fixes

- Function bodies are not correct if the source has windows newlines ([`31b4eb2`](https://github.com/cuinixam/clanguru/commit/31b4eb2176a4166e09ef3cf1ef008820890a51f0))

### Features

- Rename docs command and support myst markdown formatter ([`7b1b4ab`](https://github.com/cuinixam/clanguru/commit/7b1b4abe0be46acd8fe7dad120565cb74b4de742))

## v0.9.0 (2025-08-28)

### Features

- Add table formatter for docs generator ([`b235405`](https://github.com/cuinixam/clanguru/commit/b2354056aaa718cc21b3bf6584dc426bd950c7cf))

## v0.8.1 (2025-08-26)

### Bug fixes

- Compile commands json export is invalid ([`ff13606`](https://github.com/cuinixam/clanguru/commit/ff136067da32298093d3f0a53951b5a19af2f381))

## v0.8.0 (2025-08-25)

### Features

- Filter compile database for source files ([`635831f`](https://github.com/cuinixam/clanguru/commit/635831fe9fb1dd667569e7664dd24e1bb851843a))

## v0.7.0 (2025-08-23)

### Features

- Add mock configuration file option ([`6b993fa`](https://github.com/cuinixam/clanguru/commit/6b993faef1e2e1453d2cc9c521943dea800ede02))
- Add mock exclude patterns ([`9e51ec6`](https://github.com/cuinixam/clanguru/commit/9e51ec6b60466d143e13a915eac4e9b217c96478))
- Add mock partial link object argument ([`05a5735`](https://github.com/cuinixam/clanguru/commit/05a5735f92233b69966c0bef0fd9d6b47a951a89))
- Generate mock log file per execution ([`9e67022`](https://github.com/cuinixam/clanguru/commit/9e6702296b1277a5cc9a9f19c32bc4165c54e82e))
- Add mock generate command for gmock files ([`830a442`](https://github.com/cuinixam/clanguru/commit/830a4426eec5f4fb61d0970f8c3ac3b7dbd0f645))
- Find symbols in translation units ([`1cfebcc`](https://github.com/cuinixam/clanguru/commit/1cfebcc97e0c5f456dc06789798f6b3d579ee880))

## v0.6.2 (2025-07-07)

### Bug fixes

- Explicit jinja2 dependency missing ([`a820d94`](https://github.com/cuinixam/clanguru/commit/a820d944adf6265e70b6062a2cd38195d44ab291))

## v0.6.1 (2025-07-07)

### Bug fixes

- No apps associated with package clanguru ([`414f697`](https://github.com/cuinixam/clanguru/commit/414f69701e8fe07f890fed951888768ecdb7e6bb))

## v0.6.0 (2025-07-07)

### Features

- Add column for dependencies to the excel report objects sheet ([`a869a9e`](https://github.com/cuinixam/clanguru/commit/a869a9e8e31adf0f8d047dc87a6fca2f318073e3))
- Fixed headers while scrolling in excel report ([`8567caf`](https://github.com/cuinixam/clanguru/commit/8567caf244b3f854701eb74cea32e0bc166c2232))

## v0.5.0 (2025-07-07)

### Features

- Add objects data excel report generator ([`e9adab2`](https://github.com/cuinixam/clanguru/commit/e9adab2aa5cb953e7c07296dcc78c0c7ad957b53))

## v0.4.0 (2025-04-18)

### Features

- Create objects parent structure ([`9bf7b3a`](https://github.com/cuinixam/clanguru/commit/9bf7b3ae95985022d869f1873c51c0e20aca5299))

## v0.3.0 (2025-04-18)

### Features

- Support morel nm symbol types ([`f08ffda`](https://github.com/cuinixam/clanguru/commit/f08ffda8d77f0735d5e6c3a5ae55534d57622db6))

## v0.2.0 (2025-04-17)

### Features

- Add objects analyzer report ([`118a1ab`](https://github.com/cuinixam/clanguru/commit/118a1ab6b23569d5b5a0e63854fd204c0c3a3e5a))

## v0.1.0 (2024-10-01)

### Features

- Collect variables ([`07f507d`](https://github.com/cuinixam/clanguru/commit/07f507da310f04a2abb369092b1e20b7edab8975))
- Add basic doc generator ([`97cd5eb`](https://github.com/cuinixam/clanguru/commit/97cd5eb10ea6db65082acb9021c1feaa3657e303))
