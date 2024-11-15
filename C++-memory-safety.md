## Motivation

[Tempesta FW](https://github.com/tempesta-tech/tempesta), as well as some other our
clients' projects, is a mission critical software, working on the Internet edges.
Security and reliability of the software is the key property.

The [CISA Product Security Bad Practices](https://www.cisa.gov/resources-tools/resources/product-security-bad-practices)
demands a memory safety roadmap. This document addresses the requirement for our
C++ code. The modern C++ provides the rich set of safe programming practices, which
must be followed.


## Avoid raw memory operations

Typically a data plane (e.g. network packets processing) code is performance
crucial, so we do use custom memory allocators, which require raw memory
operations.

For such cases Rust programs must use unsafe blocks, which is equal to default
C++ mode. The "default" C++ is fast, but unsafe
(see [Herb Sutter's keynote](https://www.youtube.com/watch?v=EB7yR-1317k)).

Wherever, performance isn't crucial, at least in control plane, such as configuration
processing, safe, yet slower, C++ techniques must be used.

For example this unsafe C-like code:
```C
char buf[1024];
unsigned size = sizeof(buf) - SOME_CONSTANT;

buf[size] = '\0';

read_json_config(buf, size);
```

Should be replaces with safer:

```C++
constexpr auto size = 1024;

std::array<char, size> buf = { 0 };

read_json_config(buf, size - SOME_CONSTANT);
```

The one problem with the original code is that it involves address arithmetics,
which is easy to make a mistake in. Another problem is that it leaves the areas
of uninitialized memory: if the JSON document is shorter than `size`, then there
could be uninitialized data between the end of read string and written `\0`.


## Prefer std::unique_ptr and references to raw pointers

Wherever you use `*` for a raw pointer, make sure that you can't use `std::unique_ptr`
or references `&`. In general, for non-performance crucial code and the code, which
doesn't need to work with raw memory, use `std::unique_ptr` or `std::shared_ptr`. E.g.
instead of

```C++
tasks[i].client = new Client(foo);
```

use
```C++
tasks[i].client = std::make_unique<Client>(foo);
```

Also read [C++ Core Guidelines: R.3: A raw pointer is non-owning](http://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#r3-a-raw-pointer-a-t-is-non-owning).


## Prefer standard containers

For example instead of `char buf[100]` use `std::string`, `std::array` or `std::vector`.


## References

* [Herb Sutter: Safety, Security, Safety and C / C++ - C++ Evolution, ACCU 2024](https://www.youtube.com/watch?v=EB7yR-1317k)
* [C++ Core Guidelines](http://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)
