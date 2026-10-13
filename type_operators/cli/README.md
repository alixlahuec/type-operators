# `type_operators`

**Usage**:

```console
$ type_operators [OPTIONS] COMMAND [ARGS]...
```

**Options**:

* `--install-completion`: Install completion for the current shell.
* `--show-completion`: Show completion for the current shell, to copy it or customize the installation.
* `--help`: Show this message and exit.

**Commands**:

* `deep_partial`: Generate a permissive version of the...
* `merge`

## `type_operators deep_partial`

Generate a permissive version of the provided type(s).

**Usage**:

```console
$ type_operators deep_partial [OPTIONS]
```

**Options**:

* `--include <str>`: A list of types to force-include in the code generation process.
* `--include-mode <extend|restrict>`: If the --include parameter should restrict code generation to the provided type(s), or include the provided type(s) in addition to auto-detected exports.  [default: restrict]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--merge-pydantic-models`: If Pydantic models should be merged together when processing a union type.  [default: True]
* `--output <file>`: The path where the types should be generated.  [default: deep_partial.generated.py]
* `--type-suffix <str>`: A suffix to use for producing the names of the generated types.
* `--help`: Show this message and exit.

## `type_operators merge`

**Usage**:

```console
$ type_operators merge [OPTIONS]
```

**Options**:

* `--include <str>`: [required]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--output <file>`: The path where the types should be generated.  [default: merge.generated.py]
* `--type-name <str>`
* `--help`: Show this message and exit.
