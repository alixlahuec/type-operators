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
* `merge`: Merge the provided types into a single type.
* `omit`: Remove the provided fields from Pydantic...
* `pick`: Select the provided fields from Pydantic...
* `require`: Remove the provided fields from Pydantic...

## `type_operators deep_partial`

Generate a permissive version of the provided type(s).

**Usage**:

```console
$ type_operators deep_partial [OPTIONS]
```

**Options**:

* `--include <str>`: A list of types to force-include in the code generation process.
* `--include-mode <extend|restrict>`: If the --include parameter should restrict code generation to the provided type(s), or include the provided type(s) in addition to auto-detected exports.  [default: extend]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--merge-pydantic-models`: If Pydantic models should be merged together when processing a union type.  [default: True]
* `--output <file>`: The path where the types should be generated.  [default: deep_partial.generated.py]
* `--type-suffix <str>`: A suffix to use for producing the names of the generated types.
* `--help`: Show this message and exit.

## `type_operators merge`

Merge the provided types into a single type.

**Usage**:

```console
$ type_operators merge [OPTIONS]
```

**Options**:

* `--include <str>`: [required]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--output <file>`: The path where the types should be generated.  [default: merge.generated.py]
* `--type-name <str>`: The name to use for the generated type.
* `--help`: Show this message and exit.

## `type_operators omit`

Remove the provided fields from Pydantic models.

**Usage**:

```console
$ type_operators omit [OPTIONS]
```

**Options**:

* `--fields <str>`: [required]
* `--include <str>`: [required]
* `--include-mode <extend|restrict>`: If the --include parameter should restrict code generation to the provided type(s), or include the provided type(s) in addition to auto-detected exports.  [default: restrict]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--output <file>`: The path where the types should be generated.  [default: omit.generated.py]
* `--type-suffix <str>`: A suffix to use for producing the names of the generated types.
* `--help`: Show this message and exit.

## `type_operators pick`

Select the provided fields from Pydantic models.

**Usage**:

```console
$ type_operators pick [OPTIONS]
```

**Options**:

* `--fields <str>`: [required]
* `--include <str>`: [required]
* `--include-mode <extend|restrict>`: If the --include parameter should restrict code generation to the provided type(s), or include the provided type(s) in addition to auto-detected exports.  [default: restrict]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--output <file>`: The path where the types should be generated.  [default: pick.generated.py]
* `--type-suffix <str>`: A suffix to use for producing the names of the generated types.
* `--help`: Show this message and exit.

## `type_operators require`

Remove the provided fields from Pydantic models.

**Usage**:

```console
$ type_operators require [OPTIONS]
```

**Options**:

* `--all-fields`: If all fields should be made required, rather than specifying them by name with `--fields`.
* `--fields <str>`
* `--include <str>`: [required]
* `--include-mode <extend|restrict>`: If the --include parameter should restrict code generation to the provided type(s), or include the provided type(s) in addition to auto-detected exports.  [default: restrict]
* `--input <file>`: The path to the Python module where the types are located.  [required]
* `--output <file>`: The path where the types should be generated.  [default: require.generated.py]
* `--type-suffix <str>`: A suffix to use for producing the names of the generated types.
* `--help`: Show this message and exit.
