# Failure diagnosis (hidden tests re-run on saved workspaces, model=qwen2.5-coder:3b)

## Test-level score: mean fraction of hidden tests passed

| Task | baseline | agents | agents_rt |
|---|---|---|---|
| t01_stack | 100% (n=3) | 100% (n=3) | 100% (n=3) |
| t02_wordfreq | 75% (n=3) | 75% (n=3) | 50% (n=3) |
| t03_roman | 53% (n=3) | 73% (n=3) | 33% (n=3) |
| t04_bank | 89% (n=3) | 89% (n=3) | 89% (n=3) |
| t05_csvline | 8% (n=3) | 17% (n=3) | 33% (n=3) |
| t06_intervals | 67% (n=3) | 67% (n=3) | 57% (n=3) |
| t07_lru | 83% (n=3) | 94% (n=3) | 67% (n=3) |
| t08_calc | 27% (n=3) | 33% (n=3) | 40% (n=3) |
| **overall** | **62.8%** | **68.5%** | **58.7%** |

## t01_stack

**baseline**: 3/3 runs pass all hidden tests

**agents**: 3/3 runs pass all hidden tests

**agents_rt**: 3/3 runs pass all hidden tests

## t02_wordfreq

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x3)
- runs with output cut off by the token cap: 1

**agents**: 0/3 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x3)

**agents_rt**: 0/3 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x2)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- runs with output cut off by the token cap: 1

## t03_roman

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x2)
- failed test: test_from_roman_valid  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Invalid Roman numeral.  (x1)

**agents**: 0/3 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x1)
- runs with output cut off by the token cap: 2

**agents_rt**: 0/3 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x2)
- failed test: test_from_roman_valid  -> AssertionError: assert 2800 == 42  (x1)
- failed test: test_round_trip  -> AssertionError: assert 1000 == 1  (x1)
- failed test: test_from_roman_valid  -> KeyError: 'II'  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'II' [bad='IIII']  (x1)
- failed test: test_round_trip  -> KeyError: 'II'  (x1)
- runs with output cut off by the token cap: 1

## t04_bank

**baseline**: 1/3 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x2)

**agents**: 1/3 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw', 40)] == [('transfer_out', 40)]  (x1)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x1)

**agents_rt**: 1/3 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x1)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw', 40)] == [('transfer_out', 40)]  (x1)
- runs with output cut off by the token cap: 2

## t05_csvline

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x2)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_simple  -> AssertionError: assert ['a', 'b', 'c'] == ['a', ' b ', 'c']  (x1)
- failed test: test_quotes  -> assert ['"a,b', 'a,b', 'c'] == ['a,b', 'c']  (x1)
- failed test: test_simple  -> AssertionError: assert ['a', '', 'b', '', 'c'] == ['a', 'b', 'c']  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> AssertionError: assert ['a,b', '', 'c'] == ['a,b', 'c']  (x1)
- runs with output cut off by the token cap: 3

**agents**: 0/3 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x2)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x1)
- failed test: test_quotes  -> assert ['x', 'he said ', 'hi', 'y'] == ['x', 'he said "hi"', 'y']  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> AssertionError: assert ['a,b', '', 'c'] == ['a,b', 'c']  (x1)
- runs with output cut off by the token cap: 1

**agents_rt**: 0/3 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x2)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> NameError: name 'field' is not defined  (x1)
- failed test: test_errors  -> NameError: name 'field' is not defined  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x1)
- failed test: test_quotes  -> assert ['x', 'he said hi', 'y'] == ['x', 'he said "hi"', 'y']  (x1)

## t06_intervals

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x3)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x3)
- failed test: test_total_covered  -> assert 0 == 7  (x1)
- runs with output cut off by the token cap: 2

**agents**: 0/3 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x3)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x3)
- failed test: test_total_covered  -> assert 14 == 7  (x1)

**agents_rt**: 0/3 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x3)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x3)
- failed test: test_total_covered  -> NameError: name 'i' is not defined  (x1)
- failed test: test_total_covered  -> assert -4 == 7  (x1)
- failed test: test_total_covered  -> assert 14 == 7  (x1)
- runs with output cut off by the token cap: 1

## t07_lru

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x3)
- runs with output cut off by the token cap: 1

**agents**: 2/3 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x1)

**agents_rt**: 1/3 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x1)
- failed test: test_basic_eviction  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_get_refreshes_recency  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_update_refreshes_and_no_growth  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_contains_does_not_refresh  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_keys_order  -> NameError: name 'Node' is not defined  (x1)

## t08_calc

**baseline**: 0/3 runs pass all hidden tests
- failed test: test_unary  -> IndexError: pop from empty list  (x2)
- failed test: test_decimals_and_spaces  -> ValueError: Invalid character: .  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- failed test: test_malformed  -> IndexError: pop from empty list [bad='(1+2']  (x1)
- failed test: test_precedence_and_assoc  -> TypeError: 'in <string>' requires string as left operand, not float  (x1)
- failed test: test_unary  -> TypeError: 'in <string>' requires string as left operand, not float  (x1)
- failed test: test_division_by_zero  -> TypeError: 'in <string>' requires string as left operand, not float  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown character: .  (x1)
- runs with output cut off by the token cap: 3

**agents**: 0/3 runs pass all hidden tests
- failed test: test_unary  -> IndexError: pop from empty list  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown character: .  (x1)
- failed test: test_malformed  -> IndexError: pop from empty list [bad='(1+2']  (x1)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 2.0 == 14  (x1)
- failed test: test_unary  -> AssertionError: assert 3.0 == -3  (x1)
- failed test: test_decimals_and_spaces  -> AssertionError: assert 2.25 < 1e-09  (x1)
- failed test: test_division_by_zero  -> Failed: DID NOT RAISE <class 'ZeroDivisionError'>  (x1)
- runs with output cut off by the token cap: 1

**agents_rt**: 0/3 runs pass all hidden tests
- failed test: test_unary  -> IndexError: pop from empty list  (x3)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown character: .  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- failed test: test_malformed  -> IndexError: pop from empty list [bad='(1+2']  (x1)
- failed test: test_decimals_and_spaces  -> IndexError: pop from empty list  (x1)
