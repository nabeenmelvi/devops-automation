# Failure diagnosis (hidden tests re-run on saved workspaces, model=qwen2.5-coder:7b)

## Test-level score: mean fraction of hidden tests passed

| Task | baseline | agents | agents_rt | no_heal | no_review | baseline_devops | agents_devops |
|---|---|---|---|---|---|---|---|
| t01_stack | 100% (n=7) | 86% (n=7) | 100% (n=6) | 100% (n=6) | 100% (n=6) | 100% (n=3) | 100% (n=4) |
| t02_wordfreq | 86% (n=7) | 100% (n=6) | 88% (n=6) | 83% (n=6) | 92% (n=6) | 92% (n=3) | 100% (n=3) |
| t03_roman | 69% (n=7) | 73% (n=6) | 43% (n=6) | 47% (n=6) | 50% (n=6) | 80% (n=3) | 53% (n=3) |
| t04_bank | 44% (n=6) | 72% (n=6) | 61% (n=6) | 69% (n=6) | 75% (n=6) | 61% (n=3) | 61% (n=3) |
| t05_csvline | 75% (n=6) | 56% (n=8) | 62% (n=6) | 67% (n=6) | 75% (n=6) | 75% (n=3) | 75% (n=3) |
| t06_intervals | 83% (n=6) | 88% (n=6) | 74% (n=6) | 81% (n=6) | 79% (n=6) | 86% (n=3) | 81% (n=3) |
| t07_lru | 100% (n=6) | 100% (n=6) | 100% (n=6) | 100% (n=6) | 100% (n=6) | 100% (n=3) | 100% (n=3) |
| t08_calc | 6% (n=7) | 30% (n=6) | 40% (n=6) | 0% (n=6) | 3% (n=6) | 33% (n=3) | 0% (n=3) |
| **overall** | **69.9%** | **75.1%** | **71.0%** | **68.4%** | **71.7%** | **78.4%** | **72.4%** |

## t01_stack

**baseline**: 7/7 runs pass all hidden tests

**agents**: 6/7 runs pass all hidden tests
- collection error: NameError: name 'Any' is not defined  (x1)

**agents_rt**: 6/6 runs pass all hidden tests

**no_heal**: 6/6 runs pass all hidden tests

**no_review**: 6/6 runs pass all hidden tests

**baseline_devops**: 3/3 runs pass all hidden tests

**agents_devops**: 4/4 runs pass all hidden tests

## t02_wordfreq

**baseline**: 6/7 runs pass all hidden tests
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)

**agents**: 6/6 runs pass all hidden tests

**agents_rt**: 3/6 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x2)
- failed test: test_edge_cases  -> ValueError: n must be greater than 0  (x1)

**no_heal**: 4/6 runs pass all hidden tests
- failed test: test_basic_counts  -> AssertionError: assert [('and', 2), ('the', 3)] == [('the', 3), ('and', 2)]  (x2)
- failed test: test_edge_cases  -> AssertionError: assert [('b', 1), ('a', 2)] == [('a', 2), ('b', 1)]  (x2)

**no_review**: 5/6 runs pass all hidden tests
- failed test: test_basic_counts  -> AssertionError: assert [('and', 2), ('the', 3)] == [('the', 3), ('and', 2)]  (x1)
- failed test: test_edge_cases  -> AssertionError: assert [('b', 1), ('a', 2)] == [('a', 2), ('b', 1)]  (x1)

**baseline_devops**: 2/3 runs pass all hidden tests
- failed test: test_tie_break_alphabetical  -> AssertionError: assert [('b', 1), ('a', 1), ('c', 1)] == [('a', 1), ('b', 1), ('c', 1)]  (x1)

**agents_devops**: 3/3 runs pass all hidden tests

## t03_roman

**baseline**: 0/7 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x6)
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)

**agents**: 2/6 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_from_roman_invalid  -> KeyError: 'A' [bad='abc']  (x1)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x1)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)

**agents_rt**: 1/6 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x2)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x2)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x1)
- failed test: test_to_roman_invalid  -> TypeError: Boolean values are not valid. [bad=4000]  (x1)
- failed test: test_from_roman_invalid  -> KeyError: 'B' [bad='abc']  (x1)
- failed test: test_from_roman_valid  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_round_trip  -> ValueError: Invalid Roman numeral.  (x1)
- failed test: test_to_roman_invalid  -> TypeError: '>=' not supported between instances of 'bool' and 'str' [bad=4000]  (x1)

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

**baseline_devops**: 0/3 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x3)

**agents_devops**: 0/3 runs pass all hidden tests
- failed test: test_to_roman_invalid  -> TypeError: Boolean values are not valid. [bad=4000]  (x1)
- failed test: test_from_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='IIII']  (x1)
- failed test: test_to_roman_invalid  -> Failed: DID NOT RAISE <class 'ValueError'> [bad=4000]  (x1)
- failed test: test_known_values  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_valid  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)
- failed test: test_from_roman_invalid  -> TypeError: '>=' not supported between instances of 'int' and 'str' [bad='IIII']  (x1)
- failed test: test_round_trip  -> TypeError: '>=' not supported between instances of 'int' and 'str'  (x1)

## t04_bank

**baseline**: 0/6 runs pass all hidden tests
- failed test: test_history_is_copy_and_balance_readonly  -> Failed: DID NOT RAISE <class 'AttributeError'>  (x4)
- failed test: test_transfer_ok_and_history  -> AttributeError: 'Account' object has no attribute '_lock'  (x4)
- failed test: test_transfer_atomic_and_same_account  -> AttributeError: 'Account' object has no attribute '_lock'  (x4)
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x1)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x1)
- failed test: test_create_validation  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_deposit_withdraw  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_insufficient_funds_keeps_balance  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_transfer_ok_and_history  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_transfer_atomic_and_same_account  -> AttributeError: can't set attribute 'balance'  (x1)
- failed test: test_history_is_copy_and_balance_readonly  -> AttributeError: can't set attribute 'balance'  (x1)

**agents**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x4)

**agents_rt**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x5)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x3)
- collection error: NameError: name 'Account' is not defined  (x1)

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x4)
- failed test: test_create_validation  -> Failed: DID NOT RAISE <class 'ValueError'> [args=('  ',)]  (x1)

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x6)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x3)

**baseline_devops**: 0/3 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AttributeError: 'Account' object has no attribute '_lock'  (x3)
- failed test: test_transfer_atomic_and_same_account  -> AttributeError: 'Account' object has no attribute '_lock'  (x3)
- failed test: test_history_is_copy_and_balance_readonly  -> Failed: DID NOT RAISE <class 'AttributeError'>  (x1)

**agents_devops**: 0/3 runs pass all hidden tests
- failed test: test_transfer_ok_and_history  -> AssertionError: assert [('withdraw',...fer_out', 40)] == [('transfer_out', 40)]  (x3)
- failed test: test_transfer_atomic_and_same_account  -> assert (60 == 10)  (x3)
- failed test: test_create_validation  -> Failed: DID NOT RAISE <class 'ValueError'> [args=('  ',)]  (x1)

## t05_csvline

**baseline**: 0/6 runs pass all hidden tests
- failed test: test_quotes  -> ValueError: Unescaped double quote in field  (x5)
- failed test: test_quotes  -> ValueError: Unescaped quote in field  (x1)
- runs with output cut off by the token cap: 1

**agents**: 0/8 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x6)
- run error: TimeoutError: timed out  (x2)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- collection error: AssertionError  (x1)
- runs with output cut off by the token cap: 2

**agents_rt**: 0/6 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x6)
- failed test: test_empty_and_trailing  -> AssertionError: assert ['a', 'b'] == ['a', 'b', '']  (x1)
- failed test: test_quotes  -> AssertionError: assert [] == ['']  (x1)
- failed test: test_quotes  -> ValueError: Characters after closing quote  (x1)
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

**baseline_devops**: 0/3 runs pass all hidden tests
- failed test: test_quotes  -> ValueError: Unescaped double quote in field  (x3)
- runs with output cut off by the token cap: 1

**agents_devops**: 0/3 runs pass all hidden tests
- failed test: test_errors  -> Failed: DID NOT RAISE <class 'ValueError'>  (x2)
- failed test: test_quotes  -> ValueError: Quoted field is never closed  (x1)
- runs with output cut off by the token cap: 2

## t06_intervals

**baseline**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x1)

**agents**: 1/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x4)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x1)

**agents_rt**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_total_covered  -> assert 4 == 7  (x2)
- failed test: test_total_covered  -> assert 8 == 7  (x2)
- failed test: test_total_covered  -> NameError: name 'merged' is not defined  (x1)

**no_heal**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_total_covered  -> assert 8 == 7  (x2)

**no_review**: 0/6 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x6)
- failed test: test_total_covered  -> assert 8 == 7  (x3)

**baseline_devops**: 0/3 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x2)
- failed test: test_invalid  -> Failed: DID NOT RAISE <class 'ValueError'>  (x1)

**agents_devops**: 0/3 runs pass all hidden tests
- failed test: test_input_not_modified  -> assert [(1, 2), (5, 6)] == [(5, 6), (1, 2)]  (x3)
- failed test: test_total_covered  -> assert 8 == 7  (x1)

## t07_lru

**baseline**: 6/6 runs pass all hidden tests

**agents**: 6/6 runs pass all hidden tests

**agents_rt**: 6/6 runs pass all hidden tests

**no_heal**: 6/6 runs pass all hidden tests

**no_review**: 6/6 runs pass all hidden tests

**baseline_devops**: 3/3 runs pass all hidden tests

**agents_devops**: 3/3 runs pass all hidden tests

## t08_calc

**baseline**: 0/7 runs pass all hidden tests
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x2)
- run error: TimeoutError: timed out  (x1)
- expected module file was never created (wrong file name?)  (x1)
- collection error: collection error  (x1)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 4.0 == 1  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: Two numbers in a row  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x1)
- failed test: test_division_by_zero  -> ValueError: Two numbers in a row  (x1)

**agents**: 0/6 runs pass all hidden tests
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x2)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='']  (x1)
- failed test: test_malformed  -> IndexError: list index out of range [bad='   ']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)
- failed test: test_division_by_zero  -> ValueError: Two numbers in a row  (x1)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x1)
- failed test: test_precedence_and_assoc  -> AttributeError: 'NoneType' object has no attribute 'type'  (x1)
- failed test: test_unary  -> AttributeError: 'NoneType' object has no attribute 'type'  (x1)
- failed test: test_decimals_and_spaces  -> AttributeError: 'NoneType' object has no attribute 'type'  (x1)
- failed test: test_malformed  -> AttributeError: 'NoneType' object has no attribute 'type' [bad='']  (x1)
- failed test: test_precedence_and_assoc  -> IndexError: string index out of range  (x1)

**agents_rt**: 1/6 runs pass all hidden tests
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row  (x2)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row without an operator  (x1)
- failed test: test_unary  -> IndexError: pop from empty list  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Two numbers in a row without an operator  (x1)
- failed test: test_malformed  -> IndexError: string index out of range [bad='   ']  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Unknown characters  (x1)
- failed test: test_unary  -> ValueError: Unknown characters  (x1)
- failed test: test_division_by_zero  -> ValueError: Unknown characters  (x1)
- failed test: test_precedence_and_assoc  -> ValueError: Two numbers in a row  (x1)
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x1)
- failed test: test_malformed  -> IndexError: pop from empty list [bad='*3']  (x1)
- collection error: collection error  (x1)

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

**baseline_devops**: 0/3 runs pass all hidden tests
- failed test: test_unary  -> ValueError: could not convert string to float: ''  (x2)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x2)
- failed test: test_precedence_and_assoc  -> AssertionError: assert 4.0 == 1  (x1)
- runs with output cut off by the token cap: 2

**agents_devops**: 0/3 runs pass all hidden tests
- failed test: test_precedence_and_assoc  -> ValueError: Unknown characters  (x1)
- failed test: test_unary  -> ValueError: Unknown characters  (x1)
- failed test: test_decimals_and_spaces  -> ValueError: Unknown characters  (x1)
- failed test: test_division_by_zero  -> ValueError: Unknown characters  (x1)
- failed test: test_malformed  -> Failed: DID NOT RAISE <class 'ValueError'> [bad='1 2']  (x1)
- collection error: collection error  (x1)
- failed test: test_precedence_and_assoc  -> re.error: nothing to repeat at position 15  (x1)
- failed test: test_unary  -> re.error: nothing to repeat at position 15  (x1)
- failed test: test_decimals_and_spaces  -> re.error: nothing to repeat at position 15  (x1)
- failed test: test_division_by_zero  -> re.error: nothing to repeat at position 15  (x1)
- failed test: test_malformed  -> re.error: nothing to repeat at position 15 [bad='   ']  (x1)
- runs with output cut off by the token cap: 1
