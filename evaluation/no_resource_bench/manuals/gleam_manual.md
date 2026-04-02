# Gleam Programming Language Manual

This manual introduces the core concepts of the Gleam programming language, including syntax, types, flow control, functions, modules, and the most relevant APIs from the standard library.

---

## Basics

### Variables and Assignments

- Variables are assigned using `let`.
- Variable names can be reused (shadowed), but all values are immutable.
- Names are written in `snake_case`.
- Type annotations are optional but can be provided for clarity.

**Example:**
```gleam
let x = "Original"
let y = x
let x = "New"
// y still refers to "Original"
```

#### Type Annotations

Type annotations can be given when binding variables:
```gleam
let some_list: List(Int) = [1, 2, 3]
```
Gleam checks that the annotation matches the value.

#### Pattern Matching in Assignments

Pattern matching can be used in assignments:
```gleam
let #(a, _) = #(1, 2)
let assert [x, y] = [1, 2]
```
`let assert` is used for assertions with partial patterns.

---

### Type Checking

- Gleam has a robust static type system.
- No implicit conversions, no exceptions, no `null`.
- Use `echo` to debug print any value.

**Example:**
```gleam
io.println("My lucky number is:")
// io.println(4) // Compile error: expects String
// echo 4 // OK: prints any type
```

---

### Constants

- Defined at the top level with `const`.
- Must be literal values; functions cannot be used.
- Can be public with `pub`.

**Example:**
```gleam
const ints: List(Int) = [1, 2, 3]
const floats = [1.1, 2.2, 3.3]
```

Constants can be referenced from other modules:
```gleam
// in other_module.gleam
pub const the_answer: Int = 42

import other_module
fn main() {
  other_module.the_answer
}
```

---

### Equality

- Use `==` and `!=` for equality.
- Both sides must be of the same type.
- Equality is structural.

**Example:**
```gleam
100 == 100 // True
1.5 != 0.1 // True
```

---

### Number Formats

- Underscores can be used for readability: `1_000_000`.
- Ints: binary (`0b`), octal (`0o`), hex (`0x`).
- Floats: scientific notation (`7.0e7`).

**Example:**
```gleam
echo 1_000_000
echo 0b00001111
echo 7.0e7
```

---

### Comments and Documentation

- Single-line comments: `//`
- Function/type documentation: `///`
- Module documentation: `////`

**Example:**
```gleam
//// This module is very important.
/// The answer to life, the universe, and everything.
const answer: Int = 42
```

---

## Data Types

### Ints

- Whole numbers.
- Arithmetic and comparison operators.
- Standard library: `gleam/int`.

#### Relevant APIs (gleam/int)

- `add(a: Int, b: Int) -> Int`: Adds two integers.
- `subtract(a: Int, b: Int) -> Int`: Subtracts one int from another.
- `multiply(a: Int, b: Int) -> Int`: Multiplies two integers.
- `divide(dividend: Int, by divisor: Int) -> Result(Int, Nil)`: Truncated division.
- `modulo(dividend: Int, by divisor: Int) -> Result(Int, Nil)`: Modulo operation.
- `parse(string: String) -> Result(Int, Nil)`: Parses string as int.
- `random(max: Int) -> Int`: Random int between 0 and max.
- `is_even(x: Int) -> Bool`: Checks if even.
- `is_odd(x: Int) -> Bool`: Checks if odd.
- `to_string(x: Int) -> String`: Converts int to string.
- `to_float(x: Int) -> Float`: Converts int to float.

**Example:**
```gleam
echo 1 + 1
echo 5 / 2
echo int.max(42, 77)
```

---

### Floats

- 64-bit floating point numbers.
- Operators are not overloaded; use `+.`, `-.`, `/.`, `*.` for floats.
- Division by zero returns zero (not error).
- Standard library: `gleam/float`.

#### Relevant APIs (gleam/float)

- `add(a: Float, b: Float) -> Float`: Adds two floats.
- `subtract(a: Float, b: Float) -> Float`: Subtracts one float from another.
- `multiply(a: Float, b: Float) -> Float`: Multiplies two floats.
- `divide(a: Float, by b: Float) -> Result(Float, Nil)`: Division.
- `modulo(dividend: Float, by divisor: Float) -> Result(Float, Nil)`: Modulo.
- `parse(string: String) -> Result(Float, Nil)`: Parses string as float.
- `random() -> Float`: Random float between 0 and 1.
- `max(a: Float, b: Float) -> Float`: Larger of two floats.
- `min(a: Float, b: Float) -> Float`: Smaller of two floats.
- `to_string(x: Float) -> String`: Float to string.

**Example:**
```gleam
echo 1.0 +. 1.5
echo 5.0 /. 2.5
echo float.max(2.0, 9.5)
```

---

### Bools

- `Bool` is either `True` or `False`.
- Operators: `||`, `&&`, `!` (short-circuiting).
- Standard library: `gleam/bool`.

#### Relevant APIs (gleam/bool)

- `and(a: Bool, b: Bool) -> Bool`: Logical and.
- `or(a: Bool, b: Bool) -> Bool`: Logical or.
- `negate(bool: Bool) -> Bool`: Logical not.
- `exclusive_or(a: Bool, b: Bool) -> Bool`: XOR.
- `exclusive_nor(a: Bool, b: Bool) -> Bool`: XNOR.
- `nand(a: Bool, b: Bool) -> Bool`: NAND.
- `nor(a: Bool, b: Bool) -> Bool`: NOR.
- `to_string(bool: Bool) -> String`: Bool to string.

**Example:**
```gleam
echo True && False
echo False || True
echo bool.to_string(True)
```

---

### Nil

- `Nil` is Gleam's unit type.
- Used as a return value when there is nothing else to return.
- Not a valid value of any other type; values are not nullable.

**Example:**
```gleam
let x = Nil
echo x
let result = io.println("Hello!")
echo result == Nil
```

---

### Strings

- Written as text in double quotes.
- Can span multiple lines and contain unicode.
- Concatenate with `<>`.
- Escape sequences: `\"`, `\\`, `\f`, `\n`, `\r`, `\t`, `\u{xxxxxx}`.
- Standard library: `gleam/string`.

#### Relevant APIs (gleam/string)

- `append(to: String, suffix: String) -> String`: Concatenate.
- `reverse(string: String) -> String`: Reverse string.
- `length(string: String) -> Int`: Number of graphemes.
- `split(x: String, on: String) -> List(String)`: Split string.
- `replace(in: String, each: String, with: String) -> String`: Replace substring.
- `to_option(string: String) -> Option(String)`: Empty string to None.
- `to_graphemes(string: String) -> List(String)`: Graphemes as list.
- `to_utf_codepoints(string: String) -> List(UtfCodepoint)`: Unicode codepoints.

**Example:**
```gleam
io.println("👩‍💻 こんにちは Gleam 🏳️‍🌈")
io.println("One " <> "Two")
io.println(string.reverse("1 2 3 4 5"))
```

---

### Lists

- Ordered collections of values of the same type.
- Type: `List(Int)`, `List(String)`, etc.
- Immutable, singly-linked; efficient to add/remove at front.
- Standard library: `gleam/list`.

#### Relevant APIs (gleam/list)

- `map(list: List(a), with: fn(a) -> b) -> List(b)`: Map function.
- `filter(list: List(a), keeping: fn(a) -> Bool) -> List(a)`: Filter.
- `fold(over: List(a), from: acc, with: fn(acc, a) -> acc) -> acc`: Fold/reduce.
- `find(in: List(a), one_that: fn(a) -> Bool) -> Result(a, Nil)`: Find element.
- `length(of: List(a)) -> Int`: Length.
- `append(first: List(a), second: List(a)) -> List(a)`: Concatenate lists.
- `reverse(list: List(a)) -> List(a)`: Reverse list.
- `unique(list: List(a)) -> List(a)`: Remove duplicates.
- `is_empty(list: List(a)) -> Bool`: Check if empty.

**Example:**
```gleam
let ints = [1, 2, 3]
echo [-1, 0, ..ints]
```

---

### Tuples

- Combine multiple values of different types.
- Access elements with `.0`, `.1`, etc.
- Type: `#(Int, String)`, `#(Float, Int, Int)`, etc.

**Example:**
```gleam
let triple = #(1, 2.2, "three")
let #(a, _, _) = triple
echo triple.1
```

---

### Pairs

- 2-element tuples.
- Standard library: `gleam/pair`.

#### Relevant APIs (gleam/pair)

- `first(pair: #(a, b)) -> a`: First element.
- `second(pair: #(a, b)) -> b`: Second element.
- `swap(pair: #(a, b)) -> #(b, a)`: Swap elements.
- `map_first(of: #(a, b), with: fn(a) -> c) -> #(c, b)`: Map first.
- `map_second(of: #(a, b), with: fn(b) -> c) -> #(a, c)`: Map second.

**Example**
```gleam           
import gleam/pair     

pub fn main() {
  let my_pair = pair.new("Answer", 42)
  echo my_pair // #("Answer", 42)
  echo pair.swap(my_pair) // #(42, "Answer")

  let map_result = #(1, "A")
                  |> pair.map_first(fn(x) { x * 10 })
                  |> pair.swap
  echo map_result // #("A", 10)
}
```

---

### Dicts

- Collection of key-value pairs.
- All keys and all values must be of the same type.
- No literal syntax; use `dict.from_list`.
- Immutable and unordered.
- Standard library: `gleam/dict`.

#### Relevant APIs (gleam/dict)

- `new() -> Dict(k, v)`: New empty dict.
- `from_list(list: List(#(k, v))) -> Dict(k, v)`: From list of pairs.
- `insert(into: Dict(k, v), for: k, insert: v) -> Dict(k, v)`: Insert.
- `delete(from: Dict(k, v), delete: k) -> Dict(k, v)`: Delete.
- `get(from: Dict(k, v), get: k) -> Result(v, Nil)`: Get value.
- `has_key(dict: Dict(k, v), key: k) -> Bool`: Check key.
- `to_list(dict: Dict(k, v)) -> List(#(k, v))`: To list.

**Example:**
```gleam
let scores = dict.from_list([#("Lucy", 13), #("Drew", 15)])
scores |> dict.insert("Bushra", 16)
```

---

### Sets

- Collection of unique members of the same type.
- Implemented using dicts.
- Standard library: `gleam/set`.

#### Relevant APIs (gleam/set)

- `new() -> Set(member)`: New empty set.
- `insert(into: Set(member), this: member) -> Set(member)`: Insert.
- `delete(from: Set(member), this: member) -> Set(member)`: Delete.
- `contains(in: Set(member), this: member) -> Bool`: Contains.
- `from_list(members: List(member)) -> Set(member)`: From list.
- `to_list(set: Set(member)) -> List(member)`: To list.
- `union(of: Set(member), and: Set(member)) -> Set(member)`: Union.
- `intersection(of: Set(member), and: Set(member)) -> Set(member)`: Intersection.
- `difference(from: Set(member), minus: Set(member)) -> Set(member)`: Difference.

**Example:**
```gleam
import gleam/set

pub fn main() {
    let s1 = set.from_list([7, 8])
    let s2 = set.from_list([8, 9])
    
    let all = set.union(s1, s2)
    echo all // Set(dict: dict.from_list([#(7, Nil), #(8, Nil), #(9, Nil)]))
    
    let common = set.intersection(s1, s2)
    echo common // Set(dict: dict.from_list([#(8, Nil)]))
}
```

---

### Option

- Represents a value that may be present (`Some`) or not (`None`).
- Used for optional values, not for errors.
- Standard library: `gleam/option`.

#### Relevant APIs (gleam/option)

- `is_some(option: Option(a)) -> Bool`: Is Some.
- `is_none(option: Option(a)) -> Bool`: Is None.
- `unwrap(option: Option(a), or: a) -> a`: Extract value or default.
- `map(over: Option(a), with: fn(a) -> b) -> Option(b)`: Map.
- `then(option: Option(a), apply: fn(a) -> Option(b)) -> Option(b)`: FlatMap.
- `all(list: List(Option(a))) -> Option(List(a))`: All present.
- `values(options: List(Option(a))) -> List(a)`: Extract values.
- `from_result(result: Result(a, e)) -> Option(a)`: From result.
- `to_result(option: Option(a), e: e) -> Result(a, e)`: To result.

**Example:**
```gleam
type Person {
  Person(name: String, pet: Option(String))
}
let person_with_pet = Person("Al", Some("Nubi"))
let person_without_pet = Person("Maria", None)
```

---

### Result

- Represents the result of a computation that can succeed (Ok) or fail (Error).
- Type: `Result(value, error)` with `Ok(value)` or `Error(error)`.
- Standard library: `gleam/result`.

#### Relevant APIs (gleam/result)

- `map(result: Result(a, e), fn(a) -> b) -> Result(b, e)`: Map success.
- `try(result: Result(a, e), fn(a) -> Result(b, e)) -> Result(b, e)`: Chain.
- `unwrap(result: Result(a, e), default: a) -> a`: Extract or default.

**Example:**
```gleam
import gleam/io
import gleam/int

pub fn main() {
  let _ = echo buy_pastry(10) // Returns: Ok(5)
  let _ = echo buy_pastry(8) // Returns: Ok(3)
  let _ = echo buy_pastry(5) // Returns: Ok(0)
  let _ = echo buy_pastry(3) // Returns: Error(NotEnoughMoney(required: 5))
}

pub type PurchaseError {
  NotEnoughMoney(required: Int)
  NotLuckyEnough
}

fn buy_pastry(money: Int) -> Result(Int, PurchaseError) {
  case money >= 5 {
    True ->
      case int.random(4) == 0 {
        True -> Error(NotLuckyEnough)
        False -> Ok(money - 5)
      }
    False -> Error(NotEnoughMoney(required: 5))
  }
}
```

---

### Bit Arrays

- **Definition:** A contiguous sequence of 1s and 0s. Used for handling binary data, network protocols, or file formats.
- **Syntax:** Enclosed in double angle brackets `<< >>`. Contents are comma-separated segments.
- **Construction:** You can put integers, floats, strings (UTF-8), or other bit arrays inside.
- **Standard Library:** `gleam/bit_array`.

#### Relevant APIs (gleam/bit_array)

- `byte_size(x: BitArray) -> Int`: Returns the number of bytes.
- `bit_size(: BitArray) -> Int`: Returns the number of bits.
- `slice(from string: BitArray, at: Int, take: Int) -> Result(BitArray, Nil)`: Extracts a section.
- `to_string(bits: BitArray) -> Result(String, Nil)`: Tries to decode as UTF-8 string.
- `base64_encode(input: BitArray, padding: Bool) -> String`: Encodes to Base64.
- `base16_decode(x: String) -> Result(BitArray, Nil)`: Decodes hexadecimal string.

**Example:**
```gleam
import gleam/bit_array

pub fn main() {
    // 1. Construction
    let data = <<
      3:int,                  // Default: 8-bit unsigned integer
      100:size(16),           // 16-bit integer
      "Hello":utf8,           // UTF-8 encoded string
      3.14:float              // 64-bit float
    >>
    
    // 2. API Usage
    echo bit_array.byte_size(data)              // Returns total bytes (16)
    echo bit_array.slice(data, at: 3, take: 5)  // Returns Ok(<<72, 101, 108, 108, 111>>)
    echo bit_array.to_string(<<"Hi":utf8>>)     // Returns Ok("Hi")
    echo bit_array.base16_decode("FF")          // Returns Ok(<<255>>)
}
```

---

### Order

- Represents the result of a comparison between two values.
- It is an enumerated type with three variants: Lt (Less than), Eq (Equal), Gt (Greater than).
- Essential for sorting lists and custom comparison logic.
- Standard library: `gleam/order`.

#### Relevant APIs (gleam/order)

- `negate(order: Order) -> Order`: Invert order.
- `compare(a: Order, with: Order) -> Order`: Compare orders.
- `to_int(order: Order) -> Int`: Numeric representation.
- `reverse(orderer: fn(a, a) -> Order) -> fn(a, a) -> Order`: Reverse ordering.

**Example**:
```gleam
import gleam/int
import gleam/order

pub fn main(){
    case int.compare(5, 10) {
      order.Lt -> echo "5 is less than 10"
      order.Eq -> echo "They are equal"
      order.Gt -> echo "5 is greater than 10"
  }
}
```

---

### String Trees

- Efficient string building.
- Standard library: `gleam/string_tree`.

#### Relevant APIs (gleam/string_tree)

- `append(to: StringTree, suffix: String) -> StringTree`: Append string.
- `prepend(to: StringTree, prefix: String) -> StringTree`: Prepend string.
- `concat(trees: List(StringTree)) -> StringTree`: Concatenate trees.
- `to_string(tree: StringTree) -> String`: Convert to string.
- `is_empty(tree: StringTree) -> Bool`: Check if empty.

**Example:**
```gleam
import gleam/string_tree

pub fn main(){

  let tree = 
    string_tree.new()
    |> string_tree.append("Hello")
    |> string_tree.append(", ")
    |> string_tree.append("World!")

  echo string_tree.to_string(tree) // "Hello, World!"
}
```

---

## Functions

### Defining Functions

- Use `fn` keyword.
- Functions are private by default; use `pub` for public.
- Type annotations are optional but recommended.

**Example:**
```gleam
fn double(a: Int) -> Int {
  multiply(a, 2)
}
```

#### Function Overloading

- Not supported; only one function with a given name and type.

#### Function Heads

- Only one function head; use `case` for pattern matching.

---

### Anonymous Functions

- Use `fn()` syntax.
- Can reference variables in scope (closures).

**Example:**
```gleam
let add_one = fn(a) { a + 1 }
echo twice(1, add_one)
```

---

### Higher Order Functions

- Functions are values; can be passed, assigned, returned.

**Example:**
```gleam
fn twice(argument: Int, my_function: fn(Int) -> Int) -> Int {
  my_function(my_function(argument))
}
```

---

### Labelled Arguments and Shorthand

- Arguments can have labels for clarity and order flexibility.
- Shorthand: if variable names match labels, can omit names.

**Example:**
```gleam
fn calculate_total_cost(
  quantity quantity: Float,
  unit_price price: Float,
  discount discount: Float,
) -> Float { ... }

calculate_total_cost(quantity:, unit_price:, discount:)
```

---

### Pipelines

- Use `|>` to pass result of one expression to the next function.
- Pipes into first argument if possible, else as only argument.

**Example:**
```gleam
"Hello, Mike!"
|> string.drop_end(1)
|> string.drop_start(7)
|> io.println
```

---

## Modules and Imports

### Modules

- Code is organized into modules (files).
- Module name comes from file path.
- All code is in some module.

**Example:**
```gleam
import gleam/io
import gleam/string as text
```

---

### Imports and Unqualified Imports

Gleam uses the `import` keyword to bring external code into your module.
- **Qualified Imports (Recommended)**: By default, importing a module allows you to access its functions using the last part of the module name as a prefix (e.g., gleam/int becomes int). This makes it clear where a function comes from.
- **Unqualified Imports**: You can import specific functions or types to use them directly without a prefix using the .{name} syntax.
- **Aliasing**: You can rename a module upon import using as to resolve conflicts or shorten names.

**Example:**
```gleam
import gleam/int                 // Standard import
import gleam/io.{println}        // Unqualified import
import gleam/string as text      // Aliased import

pub fn main() {
  // Qualified: Must use the 'int.' prefix
  let sum = int.add(1, 2)

  // Unqualified: Can be used directly
  println("Hello!") 
  
  // Aliased: Uses the new name 'text.'
  text.reverse("Gleam") 
}
```

---

## Flow Control

### Case Expressions and Pattern Matching

- `case` is the main flow control, similar to `switch` but more powerful. Gleam has no built-in if-else expression.
- Supports pattern matching, destructuring, guards, and exhaustiveness checking.

**Example:**
```gleam
case x {
  0 -> "Zero"
  1 -> "One"
  _ -> "Other"
}
```

---

### Alternative Patterns

- Use `|` to match multiple patterns in a clause.
- All alternatives must bind the same variables with the same types.

**Example:**
```gleam
case number {
  2 | 4 | 6 | 8 -> "This is an even number"
  1 | 3 | 5 | 7 -> "This is an odd number"
  _ -> "I'm not sure"
}
```

---

### Guards

- Use `if` in patterns for additional conditions.
- Guard expressions cannot contain function calls, case expressions, or blocks.

**Example:**
```gleam
case numbers {
  [first, ..] if first > limit -> first
  [_, ..rest] -> get_first_larger(rest, limit)
  [] -> 0
}
```

---

### List Patterns

- Match on list length and contents.
- `[]` matches empty, `[a]` matches one element, `[1, ..]` matches starts with 1.

**Example:**
```gleam
case x {
  [] -> "Empty list"
  [1] -> "List of just 1"
  [4, ..] -> "List starting with 4"
  [_, _] -> "List of 2 elements"
  _ -> "Some other list"
}
```

---

### String Patterns

- Use `<>` in patterns to match string prefixes.

**Example:**
```gleam
case x {
  "Hello, " <> name -> name
  _ -> "Unknown"
}
```

---

### Pattern Aliases

- Use `as` to assign sub-patterns to variables.

**Example:**
```gleam
case lists {
  [[_, ..] as first, ..] -> first
  [_, ..rest] -> get_first_non_empty(rest)
  [] -> []
}
```

---

### Multiple Subjects

- Pattern match on multiple values at once.

**Example:**
```gleam
case x, y {
  0, 0 -> "Both are zero"
  0, _ -> "First is zero"
  _, 0 -> "Second is zero"
  _, _ -> "Neither are zero"
}
```

---

### Recursion and Tail Calls

- Gleam does not have for or while loops.
- Iteration is achieved primarily through:
    1. Standard Library Functions: Use list.map, list.fold, list.each, etc., for iterating over collections.
    2. Recursion: For custom iteration logic.

**Examples:**

```gleam
import gleam/io                 
import gleam/int               
import gleam/list     

pub fn main() {
  let numbers = [1, 2, 3, 4, 5, 6]
  
  // Instead of a for loop:
  list.each(numbers, fn(n) {
    io.println("Number: " <> int.to_string(n))
  })
}
```

```gleam
pub fn factorial(x: Int) -> Int {
  factorial_loop(x, 1)
}
fn factorial_loop(x: Int, accumulator: Int) -> Int {
  case x {
    0 -> accumulator
    1 -> accumulator
    _ -> factorial_loop(x - 1, accumulator * x)
  }
}
```

---

### Panic and Todo

- `panic` crashes the program when an unreachable point is hit.
- `todo` marks code as not yet implemented; crashes if run.

**Example:**
```gleam
panic as "Scores should never be negative!"
todo as "I haven't written this code yet!"
```

---

## Operators Overview

| Operator        | Gleam Syntax | Notes                                             |
|-----------------|--------------|---------------------------------------------------|
| Equal           | `==`         | Both sides must be same type, structural equality  |
| Not equal       | `!=`         | Both sides must be same type                      |
| Greater than    | `>` (Int), `>.` (Float) | Type-specific                           |
| Greater or equal| `>=` (Int), `>=.` (Float) | Type-specific                        |
| Less than       | `<` (Int), `<.` (Float) | Type-specific                           |
| Less or equal   | `<=` (Int), `<=.` (Float) | Type-specific                        |
| Boolean and     | `&&`         | Both sides must be bools                          |
| Boolean or      | `\|\|`         | Both sides must be bools                          |
| Add             | `+` (Int), `+.` (Float) | Type-specific                              |
| Subtract        | `-` (Int), `-.` (Float) | Type-specific                              |
| Multiply        | `*` (Int), `*.` (Float) | Type-specific                              |
| Divide          | `/` (Int), `/.` (Float) | Type-specific                              |
| Remainder       | `%` (Int)    | Ints only                                        |
| Concatenate     | `<>`         | Strings only                                     |
| Pipe            | `\|>`         | Pipe value into function                         |

---
