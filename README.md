# TEI-Utilities

A Python library for TEI XML document validation, data extraction and format conversion.
Format conversion and validation in batch can be used in scripts with a Python API and on command line (CLI).

#### What is TEI XML? 

A "set of guidelines which specify encoding methods for machine-readable texts, chiefly 
in the humanities, social sciences and linguistics."
(*See [Text Encoding Initiative](https://tei-c.org/).*)

#### Built-in support for the following TEI XML encoding schemas _(genres)_

- **ARTICLE**: Custom TEI schema used by the [ELTE-DH web archive](https://zenodo.org/record/5815427#.ZD_Ol45Byso).
    - Metadata also documented following the [Schema.org](https://schema.org) convention, using standardized tag names.
- **DRAMA**: Custom TEI schema used by the [ELTE-DH drama corpus](https://github.com/ELTE-DH/drama-corpus).
- **NOVEL**: Custom TEI schema used by the [ELTE-DH novel corpus](https://github.com/ELTE-DH/regenykorpusz).
- **POEM**: Custom TEI schema used by the [ELTE-DH poetry corpus](https://github.com/ELTE-DH/poetry-corpus).

_For adding new schemas see [Advanced Usage - Schema handling](#schema-handling)._<br><br>
Easy integration for TEI XML based international projects, including [COST-ELTEc](https://github.com/COST-ELTeC) and 
[DraCor](https://dracor.org/).

## Features

- **Metadata extraction:** Easily extract metadata from TEI XML documents through a uniform
Python API. _See the [TEIFile documentation](src/teiutils/tei/README.md) for usage_
- **Validation:** Validate TEI XML documents using a `.rng` file. Official [P5 Text Encoding Innitiative
validation guidelines](https://tei-c.org/guidelines/p5/) set as default. (_Download .rng file 
[here](https://tei-c.org/Vault/P5/1.7.0/xml/tei/custom/schema/relaxng/tei_all.rng)_)
- **Format conversion:** Convert TEI XML documents into the following formats
  - [Vertical XML (used by Sketch Engine)](https://www.sketchengine.eu/my_keywords/vertical/)
  - Sentence Per Line (SPL) - Body content as one sentence per line
  - [JSON Lines (JSONL)](https://jsonlines.org/) - One JSON per line including metadata and body content
  - HTML format - An unified custom HTML format built for each genre.
      - See [Advanced Usage - HTML Customisation](#html-customisation) to customise for new genres.
- **Batch processing:** Process a directory of TEI XML files, `.zip` file containing TEI XML files, or `.txt` file with 
paths of TEI XML documents at scale, using the Python API or the CLI.

## Installation

##### Via pip (preferred method)

`pip install teiutils`<br>

##### From this repository

<!-- TODO ezt még finomítani kell -->

```shell
git clone ...
cd ...
poetry install
make build
```

## Usage

*See [DETAILS](DETAILS.md) for full API documentation.*

### Metadata extraction

Use the TEIFile class to extract metadata from TEI XML documents. See documentation for 
detailed list of [available metadata extraction methods](src/TEIFILE.md).

Python API

```python
from teiutils import TEIFile
tei_doc = TEIFile('path/to/tei-xml')
print(tei_doc.title())
```

### Validation

Use the `teiutils.validate` function, along with an XML schema `.rng` validation file 
suitable for creating an `lxml.RelaxNG` object, to validate TEI XML documents at scale.

#### Using the included default P5 validation file

Python API<br>
```python
from teiutils import validate

# A .zip file of TEI XML files
validate('path/to/zipfile/of/tei-xml-files.zip')  

# Single TEI XML file
validate('path/to/tei-xml/file.xml')
```
_If validating multiple separate TEI XML files (not in directory or .zip), pre-initailize validator 
with `create_validator` for faster performance_
```python
# Faster method for multiple separate TEI XML files
from teiutils import validate, create_validator 

validator = create_validator()  # Pre-initialize validator from default .rng file

validate('path/to/tei-xml/file1.xml', validator=validator)
validate('path/to/tei-xml/file2.xml', validator=validator)
validate('path/to/tei-xml/file3.xml', validator=validator)
...
```

CLI
```shell
python3 -m teiutils validate -i path/to/zipfile/of/tei-xml-files.zip
```

#### Using custom `.rng` file

Python API

```python
from teiutils import validate, create_tei_validator
custom_validator = create_tei_validator('path/to/validator/file.rng')
validate('path/to/zipfile/of/tei-xml-files.zip', validator_file=custom_validator)
```

CLI

```shell
python3 -m teiutils validate -i path/to/zipfile/of/tei-xml-files.zip -r path/to/validator/file.rng
```

### Format conversion to vertical XML (used by Sketch Engine)

Create a single file from TEI XML files where documents are printed sequentially.

Tokenization and lemmatization are mandatory for the conversion.
The currently supported NLP pipelines are:
  - [SpaCy](https://spacy.io/) (for any language)
  - [e-magyar text processing system (emtsv)](https://github.com/nytud/emtsv) (for Hungarian)

Metadata to be included in the `<doc>` string is defined in a `.yaml` configuration file.
See [ARTICLE genre config file](configs/eltedh_config_article.yaml) for example.
If no config file is provided, [mandatory_config.yaml](src/teiutils/tei/default_configs/mandatory_config.yaml)
will be used as default.

#### Using Spacy 

Python API

```python
from teiutils import vertical
vertical('path/to/zip/file/of/tei-xml/files.zip', output_filename='files_vertical.xml', nlp_lib='spacy', config_file='path/to/config_file.yaml')
```

CLI

```shell
python3 -m teiutils vertical -i path/to/zip/file/of/tei-xml/files.zip -o files_vertical.xml --nlp spacy -c path/to/config_file.yaml
```

#### Using emtsv

Python API

```python
from teiutils import vertical
vertical('path/to/zip/file/of/tei-xml/files.zip', output_filename='files_vertical.xml', nlp_lib='emtsv', emtsv_server='emtsv.server.com', config_file='path/to/config_file.yaml')
```

CLI

```shell
python3 -m teiutils vertical -i path/to/zip/file/of/tei-xml/files.zip -o files_vertical.xml --nlp emtsv -u emtsv.server.com -c path/to/config_file.yaml
```
 
### Format conversion to SPL

Create a single file from TEI XML files where body content is printed one sentence per line. Paragraphs are separated
by one newline, and documents are separated by two newlines.

Sentence splitting are mandatory for the conversion.
The currently supported NLP pipelines are:
  - [SpaCy](https://spacy.io/) (for any language)
  - [e-magyar text processing system (emtsv)](https://github.com/nytud/emtsv) (for Hungarian)

#### Using Spacy

Python API

```python
from teifile import spl
spl('path/to/zip/file/of/tei-xml/files.zip', output_filename='files_spl.txt', nlp_lib='spacy')
```

CLI

```shell
python3 -m teiutils spl -i path/to/zip/file/of/tei-xml/files.zip -o files_spl.txt --nlp spacy
```

#### Using emtsv

Python API

```python
from teifile import spl
spl('path/to/zip/file/of/tei-xml/files.zip', output_filename='files_spl.txt', nlp_lib='emtsv', emtsv_server='emtsv.server.com')
```

CLI

```shell
python3 -m teiutils spl -i path/to/zip/file/of/tei-xml/files.zip -o files_spl.txt --nlp emtsv -u emtsv.server.com
```

### JSONL

Generate an output file where each TEI XML document is written on a single line in JSON format.
Metadata to be included as key-value pairs in the JSON format is defined in a `.yaml` configuration file.
See [ARTICLE genre config file](configs/eltedh_config_article.yaml) for an example.
If no config file is provided, [mandatory_config.yaml](src/teiutils/tei/default_configs/mandatory_config.yaml)
will be used as default.

Python API

```python
from teiutils import jsonl
jsonl('path/to/tei/zipfile/file.zip', output_filename='path/to/output/jsonl_file.json', config_file='path/to/config_file.yaml')
```

CLI

```shell
python3 -m teiutils jsonl -i path/to/tei/zipfile/file.zip -o path/to/output/jsonl_file.json -c path/to/config_file.yaml
```

### HTML

Convert TEI XML documents into custom HTML documents using a Jinja2 template.
Templates are rendered using the `TEIFile.html()` method.
Custom genre-specific Jinja2 templates are found [here](src/teiutils/tei/html/templates).
See [Advanced Usage - HTML Customisation](#html-customisation) for creating custom rendering templates.

Python API

```python
from teiutils import html
html('path/to/zipfile/of/tei-xml-files.xml', output_folder='path/to/directory')
```

CLI

```shell
python3 -m teiutils html -i path/to/zipfile/of/tei-xml-files.xml -o path/to/directory
```

## Advanced usage

For schema handling and HTML customisation see [Advanced Usage Details](docs/DETAILS.md)

### Metadata configuration file

Both the `vertical` and `jsonl` API functions include selected metadata in their outputs.
Their selection is done using a `.yaml` configuration file where for each selected metadata
the following values have to be provided:
- Name to use as label for metadata
- Name of `TEIFile` class method to extract metadata with - see method names in the [TEIFILE docs](docs/TEIFLE.md).
- Annotation `bool`. If included and set `True`, the `vertical` processing will include the metadata value as annotated 
section at the top of the body content in vertical XML format.

See [eltedh_config_article.yaml](configs/eltedh_config_article.yaml) for example.

### Excluded tags

All API functions that convert the body content of the TEI XML document can take an excluded_tags 
parameter. 
This for removing notes, or other unwanted tags from the body content.
The `excluded_tags` parameter can be one of the following:
  - A tuple of tag name strings: `('tagname1', 'tagname2')`
  - Python dictionary in the following format: `{'tagname': {'tag_attr': 'tag_attr_value', ...}`
  - A path to a configuration `.yaml` file that lists unwanted tags. See [excluded_tags.yaml](configs/excluded_tags.yaml) as example.

Each genre has a default set of excluded tags. For details see [Excluded tags details](docs/DETAILS.md#excluded-tags-details).
You can disable them by passing an empty list/tuple as the `excluded_tags` argument.

## Licence

This project is licensed under the terms of the MIT license.

## References

If you use this program, please cite the following paper:

[Indig, B., Sárközi-Lindner, Z., & Nagy, M. (2022, November). Use the Metadata, Luke!–An Experimental Joint Metadata Search and N-gram Trend Viewer for Personal Web Archives. In Proceedings of the 2nd International Workshop on Natural Language Processing for Digital Humanities (pp. 47-52).](https://aclanthology.org/2022.nlp4dh-1.7/)

```
@inproceedings{indig-etal-2022-use,
    title = "Use the Metadata, Luke! {--} An Experimental Joint Metadata Search and N-gram Trend Viewer for Personal Web Archives",
    author = {Indig, Bal{\'a}zs  and
      S{\'a}rk{\"o}zi-Lindner, Zs{\'o}fia  and
      Nagy, Mih{\'a}ly},
    booktitle = "Proceedings of the 2nd International Workshop on Natural Language Processing for Digital Humanities",
    month = nov,
    year = "2022",
    address = "Taipei, Taiwan",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2022.nlp4dh-1.7",
    pages = "47--52",
    abstract = "Many digital humanists (philologists, historians, sociologists, librarians, the audience for web archives) design their research around metadata (publication date ranges, sources, authors, etc.). However, current major web archives are limited to technical metadata while lacking high quality, descriptive metadata allowing for faceted queries. As researchers often lack the technical skill necessary to enrich existing web archives with descriptive metadata, they increasingly turn to creating personal web archives that contain such metadata, tailored to their research requirements. Software that enable creating such archives without advanced technical skills have gained popularity, however, tools for examination and querying are currently the missing link. We showcase a solution designed to fill this gap.",
}
```

## Acknowledgements

The authors acknowledge the support of the National Laboratory for Digital
Heritage. Project no. 2022-2.1.1-NL-2022-00009 has been implemented with the
support provided by the Ministry of Culture and Innovation of Hungary from the
National Research, Development and Innovation Fund, financed under the
2022-2.1.1-NL funding scheme.
