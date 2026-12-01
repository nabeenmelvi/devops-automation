# Failure diagnosis (hidden tests re-run on saved workspaces)

## Test-level score: mean fraction of hidden tests passed

| Task | baseline | agents | agents_rt | no_heal | no_review |
|---|---|---|---|---|---|
| t01_stack | 100% (n=10) | 90% (n=10) | 100% (n=9) | 100% (n=6) | 100% (n=6) |
| t02_wordfreq | 82% (n=10) | 92% (n=9) | 75% (n=9) | 83% (n=6) | 92% (n=6) |
| t03_roman | 64% (n=10) | 73% (n=9) | 40% (n=9) | 47% (n=6) | 50% (n=6) |
| t04_bank | 59% (n=9) | 78% (n=9) | 70% (n=9) | 69% (n=6) | 75% (n=6) |
| t05_csvline | 53% (n=9) | 45% (n=11) | 53% (n=9) | 67% (n=6) | 75% (n=6) |
| t06_intervals | 78% (n=9) | 81% (n=9) | 68% (n=9) | 81% (n=6) | 79% (n=6) |
| t07_lru | 94% (n=9) | 98% (n=9) | 89% (n=9) | 100% (n=6) | 100% (n=6) |
| t08_calc | 12% (n=10) | 31% (n=9) | 40% (n=9) | 0% (n=6) | 3% (n=6) |
| **overall** | **67.7%** | **73.0%** | **66.9%** | **68.4%** | **71.7%** |

## t01_stack

**baseline**: 10/10 runs pass all hidden tests

**agents**: 9/10 runs pass all hidden tests
- collection error: NameError: name 'Any' is not defined  (x1)

**agents_rt**: 9/9 runs pass all hidden tests

**no_heal**: 6/6 runs pass all hidden tests

**no_review**: 6/6 runs pass all hidden tests

## t02_wordfreq

**baseline**: 6/10 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x3)
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- runs with output cut off by the token cap: 1

**agents**: 6/9 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x3)

**agents_rt**: 3/9 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x4)
- failed test: test_edge_cases  -> ValueError: n must be greater than 0  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- runs with output cut off by the token cap: 1

**no_heal**: 4/6 runs pass all hidden tests
- failed test: test_basic_counts  -> AssertionError: assert [('and', 2), ('the', 3)] == [('the', 3), ('and', 2)]  (x2)
- failed test: test_edge_cases  -> AssertionError: assert [('b', 1), ('a', 2)] == [('a', 2), ('b', 1)]  (x2)

**no_review**: 5/6 runs pass all hidden tests
- failed test: test_basic_counts  -> AssertionError: assert [('and', 2), ('the', 3)] == [('the', 3), ('and', 2)]  (x1)
- failed test: test_edge_cases  -> AssertionError: assert [('b', 1), ('a', 2)] == [('a', 2), ('b', 1)]  (x1)

## t03_roman

**baseline**: 0/10 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x9)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x2)
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_from_roman_valid  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Invalid Roman numeral.  (x1)

**agents**: 2/9 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x6)
- failed test: test_from_roman_invalid  -> KeyError: 'A' [bad='abc']  (x1)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x1)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x1)
- runs with output cut off by the token cap: 2

**agents_rt**: 1/9 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x6)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x3)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x2)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_to_roman_invalid  -> TypeError: Boolean values are not valid. [bad=4000]  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'B' [bad='abc']  (x1)
- failed test: test_from_roman_valid  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_to_roman_invalid  -> TypeError: '>=' not supported between instances of 'bool' and 'str' [bad=4000]  (x1)
- failed test: test_from_roman_valid  -> AssertionError: assert 2800 == 42  (x1)
- runs with output cut off by the token cap: 1

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x2)
- failed test: test_from_roman_valid  -> ValueError: Invalid or non-canonical Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Invalid or non-canonical Roman numeral.  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'a' [bad='abc']  (x1)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_valid  -> RecursionError: maximum recursion depth exceeded while calling a Python object  (x1)
- failed test: test_from_roman_invalid  -> RecursionError: maximum recursion depth exceeded while calling a Python object [bad='IIII']  (x1)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_valid  -> RecursionError: maximum recursion depth exceeded  (x1)
- failed test: test_from_roman_invalid  -> RecursionError: maximum recursion depth exceeded [bad='IIII']  (x1)
- failed test: test_round_trip  -> RecursionError: maximum recursion depth exceeded  (x1)
- failed test: test_known_values  -> ValueError: Input cannot be a boolean.  (x1)
- runs with output cut off by the token cap: 1

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_from_roman_invalid  -> KeyError: 'c' [bad='abc']  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'A' [bad='abc']  (x1)
- failed test: test_from_roman_valid  -> KeyError: 'X'  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'I' [bad='IIII']  (x1)
- failed test: test_round_trip  -> KeyError: 'I'  (x1)
- failed test: test_from_roman_valid  -> ValueError: Input is not a valid Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Input is not a valid Roman numeral.  (x1)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_to_roman_invalid  -> TypeError: '>=' not supported between instances of 'bool' and 'str' [bad=4000]  (x1)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x1)
- runs with output cut off by the token cap: 1

## t04_bank

**baseline**: 1/9 runs pass all hidden tests
- failed test: test_history_is_copy_and_balance_readonly  -> Failed: DID NOT RAISE <class 'AttributeError'>  (x4)
- failed test: test_transfer_ok_and_history  -> AttributeError: 'Account' object has no attribute '_lock'  (x4)
- failed test: test_transfer_atomic_and_same_account  -> AttributeError: 'Account' object has no attribute '_lock'  (x4)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x3)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x1)
- failed test: test_create_validation  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_deposit_withdraw  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_insufficient_funds_keeps_balance  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_transfer_ok_and_history  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_transfer_atomic_and_same_account  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_history_is_copy_and_balance_readonly  -> AttributeError: can't set attribute 'balance'  (x1)

**agents**: 1/9 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x7)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x4)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw', 40)] == [('transfer_out', 40)]  (x1)

**agents_rt**: 1/9 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x3)
- collection error: NameError: name 'Account' is not defined  (x1)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw', 40)] == [('transfer_out', 40)]  (x1)
- runs with output cut off by the token cap: 2

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x4)
- failed test: test_create_validation  -> Failed: DID NOT RAISE <class 'ValueError'> [args=('  ',)]  (x1)

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x3)

## t05_csvline

**baseline**: 0/9 runs pass all hidden tests
- failed test: test_quotes  -> ValueError: Unescaped double quote in field  (x5)
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x2)
- failed test: test_quotes  -> ValueError: Unescaped quote in field  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_simple  -> AssertionError: assert ['a', 'b', 'c'] == ['a', ' b ', 'c']  (x1)
- failed test: test_quotes  -> assert ['"a,b', 'a,b', 'c'] == ['a,b', 'c']  (x1)
- failed test: test_simple  -> AssertionError: assert ['a', '', 'b', '', 'c'] == ['a', 'b', 'c']  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> AssertionError: assert ['a,b', '', 'c'] == ['a,b', 'c']  (x1)
- runs with output cut off by the token cap: 4

**agents**: 0/11 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x8)
- run error: TimeoutError: timed out  (x2)
- expected module file was never created (wrong file name?)  (x2)
- collection error: collection error  (x2)
- collection error: AssertionError  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x1)
- failed test: test_quotes  -> assert ['x', 'he said ', 'hi', 'y'] == ['x', 'he said "hi"', 'y']  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> AssertionError: assert ['a,b', '', 'c'] == ['a,b', 'c']  (x1)
- runs with output cut off by the token cap: 3

**agents_rt**: 0/9 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x8)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x2)
- failed test: test_quotes  -> AssertionError: assert [] == ['']  (x2)
- failed test: test_quotes  -> ValueError: Characters after closing quote  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> NameError: name 'field' is not defined  (x1)
- failed test: test_errors  -> NameError: name 'field' is not defined  (x1)
- failed test: test_quotes  -> assert ['x', 'he said hi', 'y'] == ['x', 'he said "hi"', 'y']  (x1)
- runs with output cut off by the token cap: 4

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x3)
- failed test: test_quotes  -> ValueError: Unescaped double quote found  (x1)
- failed test: test_quotes  -> ValueError: Unescaped double quote in quoted field  (x1)
- failed test: test_quotes  -> ValueError: Unescaped double quote in field  (x1)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x1)
- failed test: test_quotes  -> AssertionError: assert [] == ['']  (x1)
- runs with output cut off by the token cap: 1

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x4)
- failed test: test_quotes  -> ValueError: Unescaped double quote found in field: "a,b",c  (x1)
- failed test: test_quotes  -> ValueError: Unescaped double quote found  (x1)
- runs with output cut off by the token cap: 2

## t06_intervals

**baseline**: 0/9 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x9)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x4)
- failed test: test_total_covered  -> assert 0 == 7  (x1)
- runs with output cut off by the token cap: 2

**agents**: 1/9 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x7)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x4)
- failed test: test_total_covered  -> assert 14 == 7  (x1)

**agents_rt**: 0/9 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x9)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x3)
- failed test: test_total_covered  -> assert 4 == 7  (x2)
- failed test: test_total_covered  -> assert 8 == 7  (x2)
- failed test: test_total_covered  -> NameError: name 'merged' is not defined  (x1)
- failed test: test_total_covered  -> NameError: name 'i' is not defined  (x1)
- failed test: test_total_covered  -> assert -4 == 7  (x1)
- failed test: test_total_covered  -> assert 14 == 7  (x1)
- runs with output cut off by the token cap: 1

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_total_covered  -> assert 8 == 7  (x2)

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_total_covered  -> assert 8 == 7  (x3)

## t07_lru

**baseline**: 6/9 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x3)
- runs with output cut off by the token cap: 1

**agents**: 8/9 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x1)

**agents_rt**: 7/9 runs pass all hidden tests
- failed test: test_keys_order  -> TypeError: 'list' object is not callable  (x1)
- failed test: test_basic_eviction  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_get_refreshes_recency  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_update_refreshes_and_no_growth  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_contains_does_not_refresh  -> NameError: name 'Node' is not defined  (x1)
- failed test: test_keys_order  -> NameError: name 'Node' is not defined  (x1)

**no_heal**: 6/6 runs pass all hidden tests

**no_review**: 6/6 runs pass all hidden tests

## t08_calc

**baseline**: 0/10 runs pass all hidden tests
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x2)
- failed test: test_unary  -> IndexError: pop from empty list  (x2)
- failed test: test_decimals_and_spaces  -> ValueError: Invalid character: .  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 4.0 == 1  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: Two numbers in a row  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x1)
- runs with output cut off by the token cap: 3

**agents**: 0/9 runs pass all hidden tests
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x2)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 2.0 == 14  (x2)
- failed test: test_decimals_and_spaces  -> AssertionError: assert 2.25 < 1e-09  (x2)
- failed test: test_division_by_zero  -> Failed: DID NOT RAISE <class 'ZeroDivisionError'>  (x2)
- failed test: test_unary  -> IndexError: pop from empty list  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='']  (x1)
- failed test: test_malformed  -> IndexError: list index out of range [bad='   ']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)
- failed test: test_division_by_zero  -> ValueError: Two numbers in a row  (x1)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x1)
- runs with output cut off by the token cap: 1

**agents_rt**: 1/9 runs pass all hidden tests
- failed test: test_unary  -> IndexError: pop from empty list  (x4)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x2)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown character: .  (x2)
- failed test: test_malformed  -> IndexError: list index out of range [bad='']  (x2)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row without an operator  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row without an operator  (x1)
- failed test: test_malformed  -> IndexError: string index out of range [bad='   ']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Unknown characters  (x1)
- failed test: test_unary  -> ValueError: Unknown characters  (x1)
- failed test: test_division_by_zero  -> ValueError: Unknown characters  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_division_by_zero  -> Failed: DID NOT RAISE <class 'ZeroDivisionError'>  (x2)
- failed test: test_precedence_and_assoc  -> TypeError: unsupported operand type(s) for *=: 'float' and 'NoneType'  (x1)
- failed test: test_unary  -> AttributeError: 'Tokenizer' object has no attribute 'current_token'  (x1)
- failed test: test_decimals_and_spaces  -> AttributeError: 'Tokenizer' object has no attribute 'current_token'  (x1)
- failed test: test_division_by_zero  -> TypeError: unsupported operand type(s) for /=: 'float' and 'NoneType'  (x1)
- failed test: test_malformed  -> AttributeError: 'Tokenizer' object has no attribute 'current_token' [bad='1+2)']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> AssertionError: assert 3.0 == -3  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x1)
- failed test: test_malformed  -> File "<string>", line 1 [bad='*3']  (x1)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 2 == 14  (x1)
- failed test: test_unary  -> ValueError: Syntax error: Invalid factor: -  (x1)
- runs with output cut off by the token cap: 1

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_precedence_and_assoc  -> AssertionError: assert 2.0 == 14  (x1)
- failed test: test_unary  -> ValueError: Syntax error: Invalid token: -  (x1)
- failed test: test_decimals_and_spaces  -> AssertionError: assert 2.25 < 1e-09  (x1)
- failed test: test_division_by_zero  -> Failed: DID NOT RAISE <class 'ZeroDivisionError'>  (x1)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1+2)']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Unknown characters  (x1)
- failed test: test_unary  -> ValueError: Unknown characters  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown characters  (x1)
- failed test: test_division_by_zero  -> ValueError: Unknown characters  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: Two numbers in a row  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x1)
- runs with output cut off by the token cap: 2
