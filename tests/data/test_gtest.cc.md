# test_gtest.cc

```{code-block} c
:linenos:
:lineno-start: 1

/**
 * @file
 * GTest fixture used to exercise clanguru's doc generator against real
 * google-test macros (TEST, TEST_P). Expanded class names carry the
 * `_Test` suffix that gtest adds internally.
 */
#include <gtest/gtest.h>
```

```{test} power_signal_processing.test_power_stays_off
   :id: TS_PSP-001
   :tests: SWDD_PSP-001

```

```{code-block} c
:linenos:
:lineno-start: 18

TEST(power_signal_processing, test_power_stays_off)
{
    SUCCEED();
}

class BlinkPeriodTest : public ::testing::TestWithParam<int>
{
};
```

```{test} BlinkPeriodTests/BlinkPeriodTest.CalculatesCorrectBlinkPeriod/*
   :id: TS_LC-003
   :tests: SWDD_LC-101

```

```{code-block} c
:linenos:
:lineno-start: 36

TEST_P(BlinkPeriodTest, CalculatesCorrectBlinkPeriod)
{
    EXPECT_GE(GetParam(), 0);
}

INSTANTIATE_TEST_SUITE_P(BlinkPeriodTests, BlinkPeriodTest, ::testing::Values(1, 2));
```
