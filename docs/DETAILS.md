# API Details

## Validation

Python API: `validate()`<br>
CLI: `python3 -m teiutils validate`

| Parameter                                                                                                                                                                                                                                                            |    Python API     |    CLI     |
|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------:|:----------:|
| **Main input**: `required` <br>Path to a TEI XML file, a ZIP file containing TEI XML files or a TXT file containing paths to TEI XML files. If a dash is passed "-" it will expect STDIN interpreted as TEI XML file or TXT file containing paths to TEI XML files.  |   `main_input`    |     -i     |
| **Validator file**: <br> Path to `.rng` file suitable for TEI XML validation. In Python API it can be a pre-loaded lxml.RelaxNG object.                                                                                                                              | `validator_file`  |     -r     |
| **STDIN format**: <br> If main input is STDIN define its type. In Python API<br> - `stind_txt` if standard input is a TXT file with lines of paths to TEI XML documents.<br> - `stdin_xml` if standard input is an XML file. <br> For CLI pass either `-sx` or `-st` |  `stdin_format`   | -sx or -st |


## Vertical

Python API: `vertical()`<br>
CLI: `python3 -m teiutils vertical`

| Parameter                                                                                                                                                                                                                                                            | Python API           | CLI       |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------|-----------|
| **Main input**: `required`<br> TEI XML file, ZIP file containing TEI XML files, TXT file containing paths to TEI XML files, STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files                                                    | `main_input`         | -i        |
| **Output filename**: `required` <br> Filepath to write vertical output to ('-' for STDOUT).                                                                                                                                                                          | `output_filename`    | -o        |
| **NLP library**: `required` <br> 'emtsv' for Hungarian e-magyar infrastructure (requires emtsv server URL) or 'spacy' for processing with SpaCy (English/other).                                                                                                     | `nlp_lib`            | --nlp     |
| **Excluded tags**:<br> Tags to be excluded from the body content of the TEI XML document. Path to YAML file or manually defined `tuple`.                                                                                                                             | `excluded_tags`      | -e        |
| **SpaCy model**:<br> Name of downloaded SpaCy model to use. Default is `en_core_web_sm`                                                                                                                                                                              | `spacy_model`        | -s        |
| **Configuration file**:<br> Metadata configuration file (See [Advanced Usage - Metadata configuration file](#metadata-configuration-file)).                                                                                                                          |                      |           |
| **emtsv server URL**:<br> URL of emtsv server.                                                                                                                                                                                                                       | `emtsv_server`       | -u        |
| **STDIN format**: <br> If main input is STDIN define its type. In Python API<br> - `stind_txt` if standard input is a TXT file with lines of paths to TEI XML documents.<br> - `stdin_xml` if standard input is an XML file. <br> For CLI pass either `-sx` or `-st` | `stdin_format`       | -sx / -st |
| **Number of processes**:<br> Number of processes to run multiprocessing of paragraphs per document on. 1 (defualt) is single process.                                                                                                                                | `no_of_processes`    | -p        |
| **Group title**:<br> Name of optional metadata field to be added (e.g. portal_name)                                                                                                                                                                                  | `group_title`        | -t        |
| **Group name**:<br> Value to be used as the value of group_title.                                                                                                                                                                                                    | `group_name`         | -g        |
| **Group name is a directory**:<br> `True`: `group_name` is normal string. `False`: the subdirectory of `group_name` extracted from path directory will be used as value of `group_title`.                                                                            | `group_name_is_dir`  | -d        |
| **Use zip file name**:<br> `True`: the subdirectory of `group_name` extracted from path directory will be used as value of `group_title`.                                                                                                                            | `use_zip_name`       | -z        |
| **Metadata separator**:<br> Separator string to be applied on multi-value metadata.                                                                                                                                                                                  | `metadata_separator` | -m        |


## JSONL

Python API: `jsonl()`<br>
CLI: `python3 -m teiutils jsonl`

| Parameter                                                                                                                                                                                                                                                            | Python API          | CLI       |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------|-----------|
| **Main input**: `required`<br> TEI XML file, ZIP file containing TEI XML files, TXT file containing paths to TEI XML files, STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files                                                    | main_input          | -i        |
| **Output filename**: `required`<br> Filepath to write JSONL output to ('-' for STDOUT).                                                                                                                                                                              | output_filename     | -o        |
| **Excluded tags**:<br> Tags to be excluded from the body content of the TEI XML document. Path to YAML file or manually defined `tuple`.                                                                                                                             | excluded_tags       | -e        |
| **STDIN format**: <br> If main input is STDIN define its type. In Python API<br> - `stind_txt` if standard input is a TXT file with lines of paths to TEI XML documents.<br> - `stdin_xml` if standard input is an XML file. <br> For CLI pass either `-sx` or `-st` | stdin_format        | -st / -sx |
| **Metadata configuration file**:<br> Metadata configuration file (See [Advanced Usage - Metadata configuration file](#metadata-configuration-file)).                                                                                                                 | config_file         | -c        |
| **Group title**:<br> Name of optional metadata field to be added (e.g. `portal_name`)                                                                                                                                                                                | group_title         | -t        |
| **Group name**:<br> Value to be used as the value of `group_title`.                                                                                                                                                                                                  | group_name          | -g        |
| **Group name is a directory**:<br> `True`: `group_name` is normal string. `False`: the subdirectory of `group_name` extracted from path directory will be used as value of `group_title`.                                                                            | group_name_is_dir   | -d        |
| **Use zip file name**:<br> `True`: the subdirectory of `group_name` extracted from path directory will be used as value of `group_title`.                                                                                                                            | use_zip_name        | -z        |
| **Metadata separator**:<br> Separator string to be applied on multi-value metadata.                                                                                                                                                                                  | metadata_separator  | -m        |


## HTML

Python API: `html()`<br>
CLI: `python3 -m teiutils html`

| Parameter                                                                                                                                                                                                                                                            | Python API         | CLI       |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------|-----------|
| **Main input**: `required`<br> TEI XML file, ZIP file containing TEI XML files, TXT file containing paths to TEI XML files, STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files                                                    | main_input         | -i        |
| **Output folder**:<br> Path to directory where converted HTML files will be saved                                                                                                                                                                                    | output_folder      | -o        |
| **Excluded tags**: <br> Tags to be excluded from the body content of the TEI XML document. Path to YAML file or manually defined tuple.                                                                                                                              | excluded_tags      | -e        |
| **STDIN format**: <br> If main input is STDIN define its type. In Python API<br> - `stind_txt` if standard input is a TXT file with lines of paths to TEI XML documents.<br> - `stdin_xml` if standard input is an XML file. <br> For CLI pass either `-sx` or `-st` | stdin_format       | -st / -sx |
| **Jinja template**:<br> Path to Jinja2 tempalte to use for HTML rendering. See [Advanced usage - HTML Customisation](#html-customisation).                                                                                                                           | jinja_template     | -t        |


## SPL

Python API: `spl()`<br>
CLI: `python3 -m teiutils spl`

| Parameter                                                                                                                                                                                                                                                            | Python API      | CLI       |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------|-----------|
| **Main input**: `required`<br> TEI XML file, ZIP file containing TEI XML files, TXT file containing paths to TEI XML files, STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files                                                    | main_input      | -i        |
| **Output filename**: `required`<br> Filepath to write SPL output to ('-' for STDOUT).                                                                                                                                                                                | output_filename | -o        |
| **NLP library**: `required` <br> 'emtsv' for Hungarian e-magyar infrastructure (requires emtsv server URL) or 'spacy' for processing with SpaCy (English/other).                                                                                                     | nlp_lib         | --nlp     |
| **Excluded tags**:<br> Tags to be excluded from the body content of the TEI XML document. Path to YAML file or manually defined `tuple`.                                                                                                                             | excluded_tags   | -e        |
| **SpaCy model**:<br> Name of downloaded SpaCy model to use. Default is `en_core_web_sm`                                                                                                                                                                              | spacy_model     | -s        |
| **emtsv server URL**:<br> URL of emtsv server.                                                                                                                                                                                                                       | emtsv_server    | -u        |
| **STDIN format**: <br> If main input is STDIN define its type. In Python API<br> - `stind_txt` if standard input is a TXT file with lines of paths to TEI XML documents.<br> - `stdin_xml` if standard input is an XML file. <br> For CLI pass either `-sx` or `-st` | stdin_format    | -st / -sx |

<!-- TODO 1. Én különszedném az API details-t az advanced usage-től.
          2. A fenti táblázatokban a közös elemeket kivenném külön (main input, ecluded tags, STDIN format, stb.) -->

# Advanced Usage Details

### Schema handling

The `TEIFile` class can process TEI XML documents if a structure specific configuration (hereinafter referred to as genre) is included. 
These genre-specific configurations are held in the [genre_handling.py](src/teiutils/tei/genre_handling.py) script within the `handled_genres`
Python dictionary. Each key corresponds to the genre name of the specific TEI XML structure. The value
for each genre must be a tuple of four elements:
  - An XML tag sequence denoting a branch that is unique to the given TEI XML structure for genre identification.
    The `TEIFile` class identifies the given genre if successfully traversing this branch.
  - A dictionary of metadata functions. Each key is the name for given method and each value points to a function
    that extracts a specific metadata section from the TEI XML document.
  - Default excluded tags that are not regarded as part of the body content in the TEI XML. (Can be augmented or overloaded later.)
  - Path to a default Jinja2 template used for HTML rendering. (See [Advanced Usage - HTML Customisation](#html-customisation))

<!-- TODO külön fájlba venném, a DEVEL docs közé. Mármint akkor az advanced legyen a devel docs, és az API legyen külön. -->

### HTML Customisation

TEI XML documents are converted to HTML documents using the Jinja2 rendering engine.
You can write your own Jinja2 HTML templates and use the `TEIFile` class to render the metadata values extracted
from the TEI XML documents. 
Conversion of the `<body>` tag from XML to HTML is done manually with a genre-specific function that converts
each XML tag into a suitable HTML tag.
This function must be stored in the [genre_handling.py](src/teiutils/tei/genre_handling.py) script
as the `html_body` function of given genre within the `handled_genres` Python dictionary.

See [default templates](src/teiutils/tei/html/templates) for Jinja2 template implementation 
and [tei2html.py](src/teiutils/tei/html/tei2html.py) for body conversion implementation.

### Excluded tags details

The following tags are excluded from body text extraction by default for each genre:<br>
<br>__Notes/Comments__<br>
`<note>`<br>
`<div type="comments_container">`<br> <br>
__Headings/Titles/Subtitles__<br>
`<head>`<br> 
`<head type="title">`<br> 
`<head type="subtitle">`<br><br>
The following tags excluded from body text extraction by default for specific genres:<br><br>
__DRAMA__<br>
`<speaker>`
