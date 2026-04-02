# MoonBit Programming Language Manual

This manual introduces the core concepts of the MoonBit programming language, including syntax, types, flow control, functions, data structures, pattern matching, error handling, and the most relevant APIs from the standard library.


## Basics

### Expressions and Statements

MoonBit distinguishes between statements and expressions. In a function body, only the last clause should be an expression, which serves as a return value. All other lines are statements.

**Example:**
```moonbit
fn foo() -> Int {
  let x = 1
  x + 1
}
```

Expressions include:
- Value literals (numbers, booleans, strings, arrays, tuples, structs)
- Operations (arithmetic, logical, comparison)
- Accesses (e.g., `a[0]`, `r.x`, `t.0`)
- Variables and enum constructors
- Anonymous local function definitions
- `match`, `if`, `loop` expressions

Statements include:
- Named local function definitions
- Local variable bindings
- Assignments
- `return` statements
- Any expression whose return type is `Unit`

A code block can contain multiple statements and one expression; the value of the expression is the value of the code block.

---

### Variable Binding

Variables can be declared as mutable or immutable using `let mut` or `let`, respectively. A mutable variable can be reassigned to a new value, while an immutable one cannot.

**Example:**
```moonbit
let zero = 0
let mut i = 10
i = 20
```

A constant can only be declared at the top level and cannot be changed:
```moonbit
const ZERO = 0
```

For standard variables at the top level, strict rules apply:
1. Explicit Types: They require explicit type annotations unless defined using literals (e.g., numbers, strings).
2. Immutability: Top-level variables cannot be declared with let mut. To maintain mutable state at the top level, you must use a Ref (reference) type.
Example of Top-Level Mutability:

```moonbit
// Error: Top-level variables cannot be 'let mut'
// let mut global_counter = 0

// Correct: Use Ref for mutable top-level state
let global_counter : Ref[Int] = { val: 0 }

fn init {
  // Access and modify the value via the .val field
  global_counter.val = global_counter.val + 1
}
```

---

### Naming Conventions

- Variables and functions: start with lowercase letters (`a-z`), use `snake_case`.
- Constants and types: start with uppercase letters (`A-Z`), use `PascalCase` or `SCREAMING_SNAKE_CASE`.

---

### Comments and Documentation

- Single-line comments: `//`
- Function/type documentation: `///`

---

### Operations and Equality

MoonBit provides a comprehensive set of built-in operators. 

#### 1. Equality
**Structural Equality (`==`, `!=`)**:
The `==` operator checks if two values are equivalent in content.
```moonbit
let a = "hello"
let b = "hello"
println(a == b) // true
```

#### 2. Arithmetic Operations

Standard mathematical operations are supported. MoonBit does not perform implicit type conversion (e.g., you cannot add an `Int` to a `Double` without explicit conversion).

| Operator | Description  | Notes |
| :--- | :--- | :--- |
| `+` | Addition | Also concatenates `String`. |
| `-` | Subtraction | |
| `*` | Multiplication  | |
| `/` | Division  | Integer division truncates toward zero. Panics if divisor is 0,. |
| `%` | Modulo | `a % b` maintains the sign of the dividend `a`. |
| `-` | Unary Negation | e.g., `-x`. |


#### 3. Logical Operations

Used for `Bool` values. Binary operators support "short-circuit" evaluation: the second operand is not evaluated if the result is determined by the first.

*   `&&`: Logical AND (short-circuit).
*   `||`: Logical OR (short-circuit).
*   `not(x)`: Logical negation (converts `true` to `false` and vice versa),.

#### 4. Bitwise Operations

These operate on the binary representation of integers (`Int`, `Int64`, `UInt`, `Byte`, etc.).

| Operator | Description |
| :--- | :--- | 
| `&` | Bitwise AND | 
| `\|` | Bitwise OR | 
| `^` | Bitwise XOR |
| `<<` | Left Shift |
| `>>` | Right Shift |

> **Note:** Bitwise NOT is performed using the `lnot` method (e.g., `x.lnot()`) rather than a symbolic operator.


## Data Types

### Unit

The `Unit` type represents the absence of a meaningful value. It has only one value, written as `()`.

APIs:
- `default() -> Unit`: Returns the unit value.
- `to_string(self : Unit) -> String`: Converts unit to string `"()"`.

**Example:**
```moonbit
let u1 = ()
let u2 = @unit.default()
inspect(u1 == u2, content="true")
```

---

### Bool

The boolean type has two values: `true` and `false`. Used in conditional expressions and control structures.

APIs:
- `to_int(self : Bool) -> Int`: Converts to 1 (true) or 0 (false).
- `to_uint(self : Bool) -> UInt`
- `to_int64(self : Bool) -> Int64`
- `to_uint64(self : Bool) -> UInt64`


**Example:**
```moonbit
let a = true 
let b = false
let c = a && b // c = false
let d = a || b // d = true
let e = not(a) // e = false

let x = a.to_int() // x = 1
let y = b.to_int() // y = 0
```

---

### Numbers

MoonBit supports various numeric types:

| Type     | Description             | Example         |
|----------|-------------------------|-----------------|
| Int16    | 16-bit signed integer   | `(42 : Int16)`  |
| Int      | 32-bit signed integer   | `42`            |
| Int64    | 64-bit signed integer   | `1000L`         |
| UInt16   | 16-bit unsigned integer | `(14 : UInt16)` |
| UInt     | 32-bit unsigned integer | `14U`           |
| UInt64   | 64-bit unsigned integer | `14UL`          |
| Double   | 64-bit float            | `3.14`          |
| Float    | 32-bit float            | `(3.14 : Float)`|
| BigInt   | Arbitrary precision     | `10000000000000000000000N` |

Underscores can be used for readability: `1_000_000`.

APIs:
- `abs(self : Int) -> Int`: Absolute value.
- `to_be_bytes(self : Int) -> Bytes`: Big-endian bytes.
- `to_le_bytes(self : Int) -> Bytes`: Little-endian bytes.
- `Int64::from_int(i : Int) -> Int64`: Convert Int to Int64.
- `Int64::abs(self : Int64) -> Int64`: Absolute value.
- `Int64::to_be_bytes(self : Int64) -> Bytes`
- `Int64::to_le_bytes(self : Int64) -> Bytes`

**Example:**
```moonbit
let a = 1234
let b : Int = 1_000_000 + a
let unsigned_num : UInt = 4_294_967_295U
let large_num : Int64 = 9_223_372_036_854_775_807L
let unsigned_large_num : UInt64 = 18_446_744_073_709_551_615UL
```

---

### Strings

Strings hold a sequence of UTF-16 code units. Use double quotes or `#|` for multi-line strings.

APIs:
- `char_at(self : String, offset : Int) -> Char`: Unicode character at offset.
- `length(self : String) -> Int`: Number of UTF-16 code units.
- `to_array(self : String) -> Array[Char]`
- `from_array(chars : Array[Char]) -> String`
- `from_iter(iter : Iter[Char]) -> String`
- `starts_with(self : String, str : String) -> Bool`
- `ends_with(self : String, str : String) -> Bool`
- `repeat(self : String, n : Int) -> String`
- `replace(self : String, old~ : StringView, new~ : StringView) -> String`
- `split(self : String, sep : StringView) -> Iter[StringView]`
- `trim(self : String, char_set : StringView) -> StringView`

**Example:**
```moonbit
let a = "兔rabbit"
println(a.char_at(0))
println(a.char_at(1))
let b =
  #| Hello
  #| MoonBit\n
  #|
println(b)
```

---

### String vs StringView

MoonBit provides two primary ways to handle text: `String` and `StringView`. Understanding the difference is key to writing efficient code.

-   **`String`**: Represents an immutable sequence of UTF-16 code units. It owns the data. When you manipulate a string (e.g., extracting a substring), it often requires allocating new memory to store the result.
-   **`StringView`**: Represents a "window" or a slice into an existing `String` without copying the underlying data. It is lightweight and designed for efficient string manipulation, parsing, and slicing.

**Key Differences:**

| Feature | `String` | `StringView` |
| :--- | :--- | :--- |
| **Ownership** | Owns the character data | References data owned by a `String` |
| **Creation Cost** | Can be expensive (allocation) | Cheap (O(1), no allocation) |
| **Use Case** | Storing text, return values | Parsing, slicing, temporary inspection |
| **Unicode Safety**| Valid sequence of UTF-16 | Maintains proper Unicode boundaries |

**Example:**
```moonbit
fn main {
  let text = "MoonBit Language"
  
  // Creates a view (slice) from index 0 to 7 without copying memory
  // Note: Indices refer to UTF-16 code units
  let view : StringView = text[0:7] 
  
  println(view) // Output: MoonBit
}
```

> **Note:** Many standard library functions, like `trim` or `split`, return a `StringView` or `Iter[StringView]` to maximize performance by avoiding unnecessary memory allocations.

---

### Escape Sequences and Interpolation

MoonBit supports various escape sequences within string and byte literals to represent special characters.

#### String Literals (`"..."`)
String literals support standard escapes and Unicode sequences. They also support **String Interpolation** to embed variables directly.

| Sequence | Description | Example |
| :--- | :--- | :--- |
| `\n`, `\r`, `\t` | Newline, Carriage Return, Tab | `"Line\nBreak"` |
| `\\`, `\"` | Backslash, Double Quote | `"\"Quote\""` |
| `\uXXXX` | Unicode (4 hex digits) | `"\u5154"` (兔) |
| `\u{X...}` | Unicode (variable hex digits) | `"\u{1F600}"` (😀) |
| `\{expr}` | **Interpolation** | `"Value: \{x}"` |

**Interpolation Example:**
```moonbit
let name = "MoonBit"
let msg = "Hello, \{name}!" // "Hello, MoonBit!"
```

#### Byte Literals (`b"..."`)
Byte literals are sequences of raw bytes (UInt8). They have slightly different escape rules compared to strings.

| Sequence | Description | Example |
| :--- | :--- | :--- |
| `\xHH` | Hexadecimal byte value | `b"\xA9"` |
| `\oOOO` | Octal byte value | `b"\o102"` |
| `\n`, `\r`, `\t` | Standard ASCII controls | `b"\n"` |

> **Warning:** `\u` escapes are valid *only* in Strings, while `\x` and `\o` escapes are valid *only* in Byte/Bytes literals.

---

### Raw Strings
For strings that contain many special characters (like regex or code snippets), you can use raw string literals to avoid escaping.

- **Multi-line Raw String:** Uses `#|`. It preserves raw content including backslashes.
- **Interpolated Raw String:** Uses `$|`. It preserves structure but allows interpolation `\{...}`.

**Example:**
```moonbit
let json_example =
  #| {
  #|   "key": "value\n" 
  #| }
```


---

### Char

`Char` represents a Unicode code point.

APIs:
- `to_int(self : Char) -> Int`: Unicode code point.
- `to_uint(self : Char) -> UInt`
- `is_ascii(self : Char) -> Bool`
- `is_ascii_alphabetic(self : Char) -> Bool`
- `is_ascii_digit(self : Char) -> Bool`
- `is_ascii_hexdigit(self : Char) -> Bool`
- `is_ascii_lowercase(self : Char) -> Bool`
- `is_ascii_uppercase(self : Char) -> Bool`
- `is_digit(self : Char, radix : UInt) -> Bool`
- `is_numeric(self : Char) -> Bool`
- `is_printable(self : Char) -> Bool`
- `is_whitespace(self : Char) -> Bool`
- `to_ascii_lowercase(self : Char) -> Char`
- `to_ascii_uppercase(self : Char) -> Char`

**Example:**
```moonbit
let a : Char = 'A'
let b = '兔'
let zero = '\u{30}'
let zero_code = '\u0030'

let char: Char = ' '
println(char.is_whitespace()) // true
```

---

### Byte and Bytes

A byte literal is written as `b'a'` or `b'\x41'`. `Bytes` is an immutable sequence of bytes, written as `b"..."`.

APIs:
- `to_uint64(self : Byte) -> UInt64`
- `popcnt(self : Byte) -> Int`: Number of 1-bits.
- `Bytes::from_array(arr : Array[Byte]) -> Bytes`
- `Bytes::from_fixedarray(arr : FixedArray[Byte], len? : Int) -> Bytes`
- `Bytes::from_iter(iter : Iter[Byte]) -> Bytes`
- `Bytes::get(self : Bytes, index : Int) -> Byte?`
- `Bytes::iter(self : Bytes) -> Iter[Byte]`
- `Bytes::to_array(self : Bytes) -> Array[Byte]`
- `Bytes::to_fixedarray(self : Bytes, len? : Int) -> FixedArray[Byte]`
- `Bytes::op_as_view(self : Bytes, start~ : Int = .., end? : Int) -> View`

**Example:**
```moonbit
let b1 : Byte = b'a'
let b2 = b'\xff'
let b1 : Bytes = b"abcd"
let b2 = b"\x61\x62\x63\x64"
```

---

### Tuples

Tuples are fixed-size collections of elements of different types, constructed using parentheses and commas.

APIs:
- `pair(x : T, y : U) -> (T, U)`: Create a tuple.
- `fst(tuple : (T, U)) -> T`: First element.
- `snd(tuple : (T, U)) -> U`: Second element.
- `swap(tuple : (T, U)) -> (U, T)`: Swap elements.
- `curry(f : (T, U) -> V) -> ((T) -> ((U) -> V))`: Curry a function.
- `uncurry(f : (T) -> ((U) -> V)) -> ((T, U) -> V)`: Uncurry a function.

**Example:**
```moonbit
let triple = (1, 2.2, "three")
let (a, _, _) = triple // a = 1
println(triple.1) // 2.2
```

---

### Structs

Structs are similar to tuples but fields are indexed by name.

**Example:**
```moonbit
struct User {
  id : Int
  name : String
  mut email : String
}

fn main {
  let u = User::{ id: 0, name: "John Doe", email: "john@doe.com" }
  u.email = "john@doe.name"
  println(u.id)
}
```

Structs can be constructed with shorthand if variable names match field names.

---

### Enums

Enums (enumerated types) represent a set of possible values, possibly with associated data.

**Example:**
```moonbit
enum Option[T] {
  Some(T)
  None
}

fn main {
  let x : Option[Int] = Some(42)
  let y : Option[Int] = None
}
```

Enums can have labelled arguments and mutable fields.

---


### Returning Optional and Error Values

MoonBit promotes safe handling of missing values and operation failures through two primary types: `Option` and `Result`. These types allow you to return "success" or "failure" states as first-class values rather than using null pointers or exceptions for control flow.

#### The Option Type

The `Option[T]` type (aliased as `T?`) represents a value that may or may not exist. It is an enum with two variants:
*   `Some(T)`: Contains a value.
*   `None`: Represents the absence of a value.

#### Returning an Option
Use `Option` when a function might not return a valid value for certain inputs (a "partial function").

```moonbit
fn safe_div(x: Int, y: Int) -> Int? { // Int? is alias for Option[Int]
  if y == 0 {
    None
  } else {
    Some(x / y)
  }
}
fn main {

  println(safe_div(2, 0)) // None
  println(safe_div(2, 1)) // Some(2)
  let second_result = safe_div(2, 1).unwrap() // 2
}
```

#### Handling Option Values

1.  **Pattern Matching:** The most robust way to handle both cases explicitly.
    ```moonbit
    match safe_div(10, 0) {
      Some(v) => println("Result: \{v}")
      None => println("Cannot divide by zero")
    }
    ```

2.  **Unwrapping & Defaults:**
    *   `unwrap()`: Returns the value if `Some`, otherwise panics (crashes).
    *   `or(default)`: Returns the value if `Some`, otherwise returns the provided `default`.
    *   `or_else(fn)`: Lazily computes the default value only if needed.

    ```moonbit
    let val = safe_div(10, 2).or(0)      // Returns 5
    let err = safe_div(10, 0).or(0)      // Returns 0
    let lazy = safe_div(10, 0).or_else(fn() { 
      println("Computing default...")
      -1 
    }) 
    ```

3.  **Chaining Operations (`bind`):**
    Use `bind` to chain multiple operations that return `Option` without nested `match` expressions. This is useful for drilling down into data structures.

    ```moonbit
    struct Address { city: String?; zip: Int? }
    struct User { name: String; addr: Address? }

    fn get_user_zip(user: User) -> Int? {
      // Logic: User? -> Address? -> Zip?
      user.addr.bind(fn(addr) { addr.zip })
    }

    fn main {
      let u = User::{ 
        name: "Alice", 
        addr: Some(Address::{ city: Some("Paris"), zip: Some(75000) }) 
      }
      
      // Returns Some(75000)
      let zip = get_user_zip(u) 
    }
    ```

---

### The Result Type

The `Result[T, E]` type represents the outcome of an operation that can succeed or fail. It is an enum with two variants:
*   `Ok(T)`: Represents success and contains the value.
*   `Err(E)`: Represents failure and contains the error (often a String or a specific Error type).

#### Returning a Result
Use `Result` when you need to return specific details about why an operation failed.

```moonbit
fn verify_age(age: Int) -> Result[String, String] {
  if age < 0 {
    Err("Age cannot be negative")
  } else if age < 18 {
    Err("Too young")
  } else {
    Ok("Access granted")
  }
}
```

### Array and FixedArray

MoonBit provides two distinct types for sequential data storage: `Array[T]` for dynamic collections and `FixedArray[T]` for static, length-immutable sequences.

*   **`Array[T]`**: A growable vector that supports random access. It allows adding or removing elements dynamically (e.g., `push`, `pop`).
*   **`FixedArray[T]`**: A sequence with a pre-determined size. It offers better memory efficiency but its length cannot be changed after creation.


#### Common APIs (Both Types)

Both `Array` and `FixedArray` share a set of core operations for access and iteration:

*   **Access:**
    *   `length()`: Returns the number of elements.
    *   `is_empty()`: Returns `true` if the collection contains no elements.
    *   `op_get(index)`: Access element at index (enables `arr[i]` syntax). Panics if out of bounds.
    *   `op_set(index, value)`: Update element at index (enables `arr[i] = v` syntax). Panics if out of bounds.
    *   `get(index) -> Option[T]`: Safe access returning `None` if out of bounds (available in core libraries).

*   **Iteration & Transformation:**
    *   `each(fn(T))` / `eachi(fn(Int, T))`: Iterate over elements (with or without index).
    *   `map(fn(T) -> U)`: Creates a new collection by applying a function to every element.
    *   `iter()`: Returns an iterator `Iter[T]`.
    *   `fold(init, fn(acc, T))` / `rev_fold`: Reduces the collection to a single value.

*   **Sorting:**
    *   `sort()`: Sorts the collection in place (requires `T` to implement `Compare`).

#### Array Exclusive APIs (Dynamic)

These operations modify the length of the collection and are only available on `Array[T]`:

*   `push(value)`: Adds an element to the end of the array.
*   `pop() -> Option[T]`: Removes and returns the last element.
*   `insert(index, value)`: Inserts an element at a specific position, shifting subsequent elements.
*   `remove(index) -> T`: Removes an element at a specific index.
*   `clear()`: Removes all elements, setting length to 0 (capacity remains).
*   `resize(new_len, default_val)`: Resizes the array, truncating or padding with a default value.
*   `append(other_array)`: Appends all elements from another array.

**Example:**

```moonbit
fn main {
  // 1. Dynamic Array
  // Created using array literal syntax
  let dynamic_arr = []
  dynamic_arr.push(4) // OK: Array grows to [4]
  
  // 2. Fixed Array
  // Created using array literal syntax with explicit type annotation
  let fixed_arr : FixedArray[Int] = []
  // fixed_arr.push(4) // Error: FixedArray does not support push
}
```

#### ArrayView

`ArrayView[T]` represents a lightweight "window" (or slice) into an existing `Array` or another `ArrayView`. It allows you to process or manipulate a segment of a collection without the performance cost of copying the data.

**Key Characteristics:**
*   **Zero-Copy Creation**: Creating a view is an O(1) operation. It creates a reference structure pointing to the existing data buffer.
*   **Reference Semantics**: Views hold a reference to the underlying array. **Modifying elements through a view will modify the original array**.
*   **Relative Indexing**: Indices accessed via a view are relative to the view's start, not the original array's start.

**Creation (Slicing Syntax):**
You can create a view using the `[start:end]` syntax. The `start` index is inclusive, and the `end` index is exclusive.
*   `arr[start:end]`: View from `start` to `end`.
*   `arr[start:]`: View from `start` to the end of the array.
*   `arr[:end]`: View from the beginning to `end`.
*   `arr[:]`: View of the entire array.

**APIs:**
*   `length(self) -> Int`: Returns the number of elements in the view.
*   `op_get(self, index : Int) -> T`: Access element at `index`. Panics if out of bounds.
*   `op_set(self, index : Int, value : T) -> Unit`: Update element at `index`. Panics if out of bounds.
*   `to_array(self) -> Array[T]`: Creates a **new** independent `Array` containing a copy of the view's elements.
*   `map_inplace(self, f : (T) -> T) -> Unit`: Applies function `f` to each element, updating the underlying array in place.
*   `swap(self, i : Int, j : Int) -> Unit`: Swaps two elements within the view.
*   `iter(self) -> Iter[T]`: Returns an iterator over the view elements.

**Example:**
```moonbit
fn main {
  let arr = [1, 2, 3, 4, 5, 6]
  
  // Create a view containing elements at indices 1, 2, 3 (values 2, 3, 4)
  let view = arr[1:4] 

  println(view.length()) // Output: 3
}
```

---

### List

Lists are immutable, singly-linked collections, efficient for prepend and recursive operations.

APIs:
- `prepend(self : T[A], head : A) -> T[A]`
- `length(self : T[A]) -> Int`
- `is_empty(self : T[A]) -> Bool`
- `head(self : T[A]) -> A?`
- `tail(self : T[A]) -> T[A]`
- `nth(self : T[A], n : Int) -> A?`
- `map(self : T[A], f : (A) -> B) -> T[B]`
- `filter(self : T[A], f : (A) -> Bool) -> T[A]`
- `fold(self : T[A], init~ : B, f : (B, A) -> B) -> B`
- `rev(self : T[A]) -> T[A]`
- `concat(self : T[A], other : T[A]) -> T[A]`
- `flatten(self : T[T[A]]) -> T[A]`
- `sort(self : T[A]) -> T[A]`
- `to_array(self : T[A]) -> Array[A]`
- `from_array(arr : Array[A]) -> T[A]`

**Example:**
```moonbit
let empty_list : @list.T[Int] = @list.new()
let list = @list.of([1, 2, 3, 4, 5])
let list2 = list.prepend(0)
```

---

### Map and HashMap

Maps are collections of key-value pairs. MoonBit provides several map types with different underlying implementations:

-   **`Map[K, V]`**: A mutable linked hash map that **preserves insertion order**. Available in the standard library prelude.
-   **`@hashmap.T[K, V]`**: A mutable hash map based on Robin Hood hashing. It is generally faster but does not preserve insertion order.
-   **`@sorted_map.T[K, V]`**: A mutable map backed by an AVL tree. Keys are iterate in **sorted order**.


**APIs (Differences highlighted):**

*   **Common:**
    *   `get(self, key) -> V?`: Returns `Some(v)` or `None`.
    *   `remove(self, key) -> Unit`: Removes the entry.
    *   `contains(self, key) -> Bool`: Checks existence.
    *   `size(self) -> Int`: Number of elements.
    *   `iter(self) -> Iter[(K, V)]`: Iterator over pairs.

*   **Insertion Methods:**
    *   `Map` / `@hashmap`: Use **`set(key, value)`**.
    *   `@sorted_map`: Uses **`add(key, value)`**.

**Example:**

```moonbit
fn main {
  // 1. Standard Map (Linked Hash Map)
  let map : Map[String, Int] = { "x": 1, "y": 2 }
  map.set("z", 3) // Uses 'set'
  println(map) // {"x": 1, "y": 2, "z": 3}

  // 2. HashMap (Robin Hood)
  let hashmap = @hashmap.new()
  hashmap.set("a", 1) // Uses 'set'
  println(hashmap) // HashMap::of([("a", 1)])

  // 3. SortedMap (AVL Tree)
  let sorted_map = @sorted_map.new()
  sorted_map.add(3, "three") // Uses 'add' specific to SortedMap
  sorted_map.add(1, "one")   // Iteration will be: 1, 3
  println(sorted_map) // @sorted_map.of([(1, "one"), (3, "three")])
}
```

---

### Set and HashSet

Sets are collections of unique elements.

-   **`@set.Set[T]`**: A mutable linked hash set that **preserves insertion order**.
-   **`@hashset.T[T]`**: A mutable hash set based on Robin Hood hashing.
-   **`@sorted_set.T[T]`**: A mutable set backed by a **Red-Black tree**. Elements are iterated in **sorted order**.

**APIs (Differences highlighted):**

*   **Common:**
    *   `remove(self, value) -> Unit`: Removes the element.
    *   `contains(self, value) -> Bool`: Checks existence.
    *   `size(self) -> Int`: Number of elements.
    *   `union`, `intersection`, `difference`: Set operations.

*   **Insertion Methods:**
    *   `@set.Set` / `@sorted_set`: Use **`add(value)`**.
    *   `@hashset`: Uses **`insert(value)`**.

**Example:**

```moonbit
fn main {
  // 1. Standard Set
  let set = @set.new()
  set.add(4) // Uses 'add'

  // 2. HashSet (Robin Hood)
  let hash_set = @hashset.new()
  hash_set.insert(10) // Note: HashSet uses 'insert'

  // 3. SortedSet (Red-Black Tree)
  let sorted_set = @sorted_set.new()
  sorted_set.add(5) // Uses 'add'
  sorted_set.add(1) // Iteration will be: 1, 5
}
```

---

### Queue, Deque, and Priority Queue

MoonBit provides specialized queue implementations for different use cases.

-   `@queue.T[A]`: A standard First-In-First-Out (FIFO) queue.
-   `@deque.T[A]`: A Double-Ended Queue (implemented as a ring buffer) allowing insertion and removal at both ends.
-   `@priority_queue.T[A]`: A generic Priority Queue (implemented as a pairing heap). **Note:** By default, this is a **Max-Heap** (pops the largest element first).


**APIs:**

*   **Common:**
    *   `length(self) -> Int`
    *   `is_empty(self) -> Bool`
    *   `clear(self) -> Unit`
    *   `iter(self) -> Iter[A]`
*   **Queue specific:**
    *   `push(self, value)`: Adds to the back.
    *   `pop(self) -> A?`: Removes from the front.
    *   `peek(self) -> A?`: Inspects the front.
*   **Deque specific:**
    *   `push_front(self, value)` / `push_back(self, value)`
    *   `pop_front(self) -> A?` / `pop_back(self) -> A?`
    *   `front(self) -> A?` / `back(self) -> A?`
*   **Priority Queue specific:**
    *   `push(self, value)`
    *   `pop(self) -> A?`: Removes the maximum element.
    *   `peek(self) -> A?`: Inspects the maximum element.

**Examples:**

```moonbit
fn main {
  // 1. Queue (FIFO)
  let q = @queue.new()
  q.push(1)
  q.push(2)
  println(q.pop()) // Output: Some(1)

  // 2. Deque (Double-Ended)
  let d = @deque.new()
  d.push_front(1)
  d.push_back(2) 
  println(d.pop_front()) // Output: Some(1)
  println(d.pop_back())  // Output: Some(2)

  // 3. Priority Queue (Max-Heap)
  // Note: Pops the largest element first
  let pq = @priority_queue.of([1, 2, 3])
  println(pq.pop()) // Output: Some(3)
  println(pq.peek()) // Output: Some(2)
}
```

---

### Iter and Iter2

Iterators (`Iter[T]`) provide a lazy, efficient mechanism for traversing sequences without creating intermediate collections. `Iter2[A, B]` is used for traversing sequences of pairs (like indices and values, or map keys and values).


**APIs:**

*   **Transformation:**
    *   `map(self : Iter[T], f : (T) -> R) -> Iter[R]`
    *   `filter(self : Iter[T], f : (T) -> Bool) -> Iter[T]`
    *   `flat_map(self : Iter[T], f : (T) -> Iter[R]) -> Iter[R]`
    *   `take(self : Iter[T], n : Int) -> Iter[T]`
    *   `drop(self : Iter[T], n : Int) -> Iter[T]`
*   **Consumption (Terminal Operations):**
    *   `each(self : Iter[T], f : (T) -> Unit) -> Unit`
    *   `fold(self : Iter[T], init~ : B, f : (B, T) -> B) -> B`
    *   `collect(self : Iter[T]) -> Array[T]`
    *   `to_array(self : Iter[T]) -> Array[T]` (Alias for collect)
    *   `count(self : Iter[T]) -> Int`: **Note:** This consumes the iterator and is O(n).
    *   `head(self : Iter[T]) -> T?`: Returns the first element.
*   **Combination:**
    *   `concat(self : Iter[T], other : Iter[T]) -> Iter[T]`

**Example:**

```moonbit
fn main {
  let numbers = [1, 2, 3, 4, 5, 6]

  // Lazy transformation pipeline
  let mut sum = 0
  let sum_numbers = numbers.iter()
    .each((x) => { sum = sum + x }) // sum = 21
  
  // Using Iter2 for index tracking
  let chars = ['a', 'b', 'c']
  chars.iter().eachi(fn(index, char) {
    println("\{index}: \{char}")
  })
}
```

---

### Rational

The `Rational` type represents rational numbers as fractions.

APIs:
- `new(numerator : Int64, denominator : Int64) -> T?`
- `abs(self : T) -> T`
- `neg(self : T) -> T`
- `reciprocal(self : T) -> T`
- `to_double(self : T) -> Double`
- `floor(self : T) -> Int64`
- `ceil(self : T) -> Int64`
- `trunc(self : T) -> Int64`
- `fract(self : T) -> T`
- `is_integer(self : T) -> Bool`

**Example:**
```moonbit
let a = @rational.new(1L, 2L).unwrap()
let b = @rational.new(1L, 3L).unwrap()
assert_eq(a + b, @rational.new(5L, 6L).unwrap())
```

---

## Functions

### Defining Functions

Top-level functions are defined with the `fn` keyword. Arguments and return types must be explicitly annotated.

**Example:**
```moonbit
fn add(x : Int, y : Int) -> Int {
  x + y
}
```

---

### Anonymous and Local Functions

Local functions can be named or anonymous. Type annotations can often be omitted for local functions.

**Example:**
```moonbit
let answer: () -> Int = fn () {
  fn real_answer(i) { 42 }
  real_answer("Ultimate Question")
}
let x: Int = answer()
```

Functions are first-class values and can be passed, assigned, or returned.

---

### Function Types

Function types are written as:
```
(<param type>, ...) -> <return type>
```
For example: `(Int, String) -> Int`

---

### Pipelines and Cascade Operator

The pipeline operator `|>` passes the result of one expression to the next function, typically as the first argument.

**Example:**
```moonbit
fn main {
  let raw_input = "  moonbit language  "
  let clean_title = raw_input
    |> String::trim(" ")      // "moonbit language"
    |> StringView::to_upper()     // "MOONBIT LANGUAGE"
    
  println(clean_title)
}
```

The cascade operator `..` is used for chaining mutable operations on the same value.

**Example:**
```moonbit
fn main {
  let result = StringBuilder::new()
  ..write_char('a')
  ..write_char('a')
  ..write_object(1001)
  ..write_string("abcdef")
  .to_string()
  println(result) // "aa1001abcdef"
}
```

---

### Function Aliases

Functions can have alternative names via `fnalias`.

**Example:**
```moonbit
fnalias @hashmap.new as hashmap_new
fnalias @moonbitlang/core/prelude.tap
```

---

## Pattern Matching and Control Flow

### Conditional Expressions

Conditional expressions use `if`, `else if`, and `else`.

**Example:**
```moonbit
if x == y {
  expr1
} else if x == z {
  expr2
} else {
  expr3
}
```

---

### Match Expressions

The `match` expression allows pattern matching on values, including literals, constants, structs, enums, arrays, maps, and JSON.

**Example:**
```moonbit
match x {
  0 => println("zero")
  1 => println("one")
  value => println(value)
}
```

Patterns can use `_` as a wildcard and `..` to ignore remaining fields.

---

### Guards and is Expressions

Guards are used to check invariants or add conditions to patterns.

**Example:**
```moonbit
guard index >= 0 && index < array.length() else { None }
Some(array[index])
```

The `is` expression checks if a value matches a pattern and can bind variables.

**Example:**
```moonbit
if x is Some(v) && v >= 0 { ... }
```

---

### While and For Loops

MoonBit supports `while` and C-style `for` loops.

**Example:**
```moonbit
fn main {
  let mut i = 5
  while i > 0 {
    println(i)
    i = i - 1
  }    
}
```

C-style for loop:
```moonbit
fn main {
  for i = 0; i < 5; i = i + 1 {
    println(i)
  }  
}
```

`for .. in` loops can iterate over arrays, lists, maps, and other iterables.

**Example:**
```moonbit
fn main {
  for x in [1, 2, 3] {
    println(x)
  }
}
```

---

## Error Handling

### Error Types

All error values can be represented by the `Error` type, but concrete error types must be defined using `type!`.

**Example:**
```moonbit
type! DivError String
```

Error types can be promoted to `Error` and pattern matched.

---

### Throwing and Handling Errors

Use `raise` to interrupt execution and return an error. Functions that may return errors annotate the return type with `!ErrorType`.

**Example:**
```moonbit
fn div(x : Int, y : Int) -> Int!DivError {
  if y == 0 {
    raise DivError("division by zero")
  }
  x / y
}
```

The `!` suffix can be used for functions that may throw errors.

---

### Try/Catch and Result Transformation

Use `try` and `catch` to handle errors.

**Example:**
```moonbit
try div!(42, 0) catch {
  DivError(s) => println(s)
} else {
  v => println(v)
}
```

You can also transform errors into `Result` values using `try?` or `?` after the function name.

**Example:**
```moonbit
let res = div?(6, 3)
inspect!(res, content="Ok(2)")
```

---