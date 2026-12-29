# Measurements you supply

An engine measures what is listed under
[measured values](../reference/measured.md). Some things it cannot: how long the
sun reaches a window, how loud a room is, what a simulation says. A package can
declare such a measurement, and whoever checks supplies its results as a file
that another program computed.

- **The package declares it.** The declaration in `measurements` says what is
  measured, in which dimension, for which objects and with which arguments. It
  never says how, and it brings no program.
- **You supply the results.** They come as a file beside the model, never inside
  a package. An engine starts no program: it reads the file.
- **A rule reads them** as a property of the reserved set `axioval:supplied`,
  named by the measurement's ID.

`measurements` and `axioval:supplied` need format version 0.3.0.

??? example "Show a declared measurement"
    ```pkl
    measurements {
      ["org.example:sunlight-hours"] {
        name { default = "Hours of sunlight on 17 January" }
        dimension = "time"
        definedFor = new Selectors.EntityTypeSelector {
          objectType = "org.example:window"
        }
        arguments {
          ["day"] = new Values.StringValue { value = "01-17" }
        }
      }
    }
    ```

??? example "Show a rule's requirement that reads it"
    ```pkl
    new Expressions.CompareExpression {
      operator = "greaterThanOrEquals"
      left = new Expressions.PropertyExpression {
        propertySet = "axioval:supplied"
        property = "org.example:sunlight-hours"
      }
      right = new Expressions.LiteralExpression {
        value = new Values.QuantityValue { value = 1.0; unit = "h" }
      }
    }
    ```

## The results file

A results file is JSON. It names the measurement, the program that computed it,
the day, and the models it was computed on, then states one result per object, by
its GlobalId:

| Result | Means |
| --- | --- |
| `{"value": 3.5}` | the value |
| `{"lower": 0.8, "upper": 1.1}` | an interval sure to hold the value |
| `{"notMeasured": "…"}` | the program could not measure the object, and why |

??? example "Show a results file"
    ```json
    {
      "format": "axioval.measurements",
      "formatVersion": "0.1.0",
      "measurement": "org.example:sunlight-hours",
      "arguments": {"day": {"type": "string", "value": "01-17"}},
      "computedBy": {"name": "sunpath", "version": "2.3.0"},
      "date": "2027-01-04",
      "models": ["sha256:9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"],
      "unit": "h",
      "results": {
        "2O2Fr$t4X7Zf8NOew3FLOH": {"value": 3.5},
        "1hOSvn6df7F8_7GcBWlRGQ": {"lower": 0.8, "upper": 1.1},
        "3cUkl32yn9qRSPvBJVyWYp": {"notMeasured": "the window has no opening in its wall"}
      }
    }
    ```

[`measurements.schema.json`](https://github.com/axioval/mcs/blob/main/contract/measurements.schema.json)
states the file completely. It has a version of its own, `formatVersion`.

## When a rule stays open

Nothing is ever filled in. An object is not evaluated, and the report says why,
when

- no file was supplied, or none states a result for it;
- the program could not measure it;
- the results were computed on another revision of the model, or with other
  arguments than declared;
- the measurement is not defined for it; or
- the limit lies inside its interval.

A file in a unit of another dimension than declared is refused before anything is
checked.

!!! warning "A supplied result is as good as its program"
    The engine vouches for the file it read, not for the program behind it. A
    supplied value is never marked exact, and every finding names the program and
    the file, so whoever reads a report can tell it from what the engine measured
    itself.
