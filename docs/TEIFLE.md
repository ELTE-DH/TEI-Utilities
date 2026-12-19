### The TEIFile class

The `TEIFile` class is used to represent a single TEI XML document
to make its metadata and content accessible easily. 

**Parameters:**

- `path_or_fh`: A path to a TEI XML file or its file handle
- `content`: TEI XML document as string or bytes
- `validator`: Path to TEI XML `.rng` validator file or equivalent `RelaxNG` object
- `pass_error`: Determine if an exception should be raised (False) or not (True), when TEI XML validation
    does not pass without error
- `excluded_tags`: List of XML tags to exclude from extracted text. Can be manually defined tuple (see [teifile.py](../src/teiutils/tei/teifile.py) for formats) or path to YAML file (see [excluded_tags.yaml](../configs/excluded_tags.yaml) for example). 
- `no_data`: String to use as return value for missing metadata. Default is `NO_DATA` 

<!-- TODO itt mit vársz a py fájlra való hivatkozástól? Nem jöttem rá, hogy mit kell látni, amit nem lehet leírni szövegesen vagy mit kellene nézni a kódban. -->

> Note that only one of the `path_or_fh` or `content` parameters should be provided to the TEIFile class at a time,
> as they are mutually exclusive.

<!-- TODO Ez a docstring kikopizva. Az kellene megoldani, hogy ne legyen két helyen ugyanaz más formázással, mert akkor mindig két helyen kell figyelni a módosításnál. Ha nincs más mód, akkor így kell hagyni. Nincs ötletem jelenleg. -->

The metadata extraction methods of the TEIFile class are customised for each genre 
of TEI XML document. There are mandatory methods that are present in for all genres. These
are annotated with the [mandatory] tag. There are also non-mandatory methods that extract 
metadata specific to a certain genre. The non-mandatory methods are annotated with 
`A` (Article), `P` (Poem), `N` (Novel), `D` (Drama) to signify which genres are handled by the method.
Note that several non-mandatory methods are applicable to all genres.

### 1. String based metadata
These methods return a string. If not found, they return the `no_data` parameter.
<br>

| Method description                                                                                          | Method name       | Genres          | Extra parameters                                                                                                                                       |
|-------------------------------------------------------------------------------------------------------------|-------------------|-----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Title:**<br>Main and Sub title data from `<titleStmt>` tag                                                | .title()          | mandatory       | `flat`: If `True`, main- and sub-titles will be returned as string, if `False`, as `tuple`.<br>`sep`: Character to separate main-title from sub-title. |
| **Author:**<br>Author data from `<titleStmt>` tag                                                           | .author()         | mandatory       | `flat`: If `True`, authors will be returned as one string, if `False`, as `tuple`.<br>`sep`: Character to separate authors with.                       |
| **Publish date:**<br>Publish date of archived document (print in first edition for Drama, unknown for Poem) | .date_published() | mandatory       |                                                                                                                                                        |
| **Main title:**<br>Main title of document. Only title if no distinction.                                    | .main_title()     | `A` `D` `N` `P` |                                                                                                                                                        |
| **Sub-title:**<br>Sub-title of document if found.                                                           | .sub_title()      | `A` `D` `N` `P` |                                                                                                                                                        |
| **Modification date:**<br>Date of modification of original document.                                        | .date_modified()  | `A`             |                                                                                                                                                        |
| **Source:**<br>Referenced source of document.                                                               | .source()         | `A`             |                                                                                                                                                        |
| **Section:**<br>Section/category of document (e.g.: news column)                                            | .section()        | `A`             |                                                                                                                                                        |
| **Keywords:**<br>Keywords/hashtags/tags associated with document                                            | .keywords()       | `A`             |                                                                                                                                                        |
| **URL:**<br> URL of original source                                                                         | .url()            | `A`             |                                                                                                                                                        |
| **Further pages URLs:**<br> URLs of further pages associated with document, if applicable.                  | .pages()          | `A`             | `flat`: If `True`, URLs will be returned as string, if `False`, as `tuple`.<br>`sep`: Character to separate URLs.                                      |
| **Part of:**<br>Larger publication or entity that document is part of (e.g.: news portal)                   | .ispartof()       | `A`             |                                                                                                                                                        |
| **Author ID:**<br>VIAF ID or Wikidata ID of Author                                                          | .author_id()      | `D` `N` `P`     | `sep`: Character to separate ID type from ID.                                                                                                          | 


### 2. Python dictionary based metadata
These methods return a Python dictionary with keys as TEI XML tag names and values as 
the content of the tags.

| Method description                                                                                                                              | Method name    | Genres          | Extra Parameters                                                                                                                                                                                                              |
|-------------------------------------------------------------------------------------------------------------------------------------------------|----------------|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Responsibility:**<br>All data taken from the \<respStmt> tag - contributors to document creation                                              | .resp()        | `A` `D` `N` `P` | `filter_attrs`: metadata keys to return                                                                                                                                                                                       |
| **Extent:**<br>All data taken from the \<extent> tag                                                                                            | .extent()      | `N` `P`         | `filter_attrs`: metadata keys to return                                                                                                                                                                                       |
| **Bibl:**<br>All data take from the \<bibl> tag(s)                                                                                              | .bibl()        | `A` `D` `N` `P` | `filter_attrs`: metadata keys to return                                                                                                                                                                                       |
| **Publication:**<br>All data taken from the \<publicationStmt> tag                                                                              | .publication() | `A` `N` `P`     |                                                                                                                                                                                                                               |
| **Language:**<br>Language and/or language code of document content                                                                              | .language()    | `D` `N`         | `filter_attrs`: metadata keys to return                                                                                                                                                                                       |
| **Characters:**<br>Characters in document (e.g.: cast list)                                                                                     | .characters()  | `D`             | In Dramas`filter_attrs` options are "MALE" or "FEMALE".<br>`flat`: If `True`, characters will be returned as string, if `False`, as `tuple`.<br>`sep`: Character to separate name (character) strings if returned as string.  |
| **Revision:**<br>All data from \<revisionDesc> tag                                                                                              | .revision()    | `A` `N` `P`     |                                                                                                                                                                                                                               |
| **Xenodata:**<br>All data from xenodata tag. <br>For `A` (Article) the `xenodata_block` argument is mandatory. Options: `tei`, `source`, `warc` | .xenodata()    | `A` `N`         | `filter_attrs`: metadata keys to return                                                                                                                                                                                       |
| **Textclass:**<br>All data from the \<textClass> tag                                                                                            | .textclass()   | `P`             |                                                                                                                                                                                                                               |
| **Encoding:**<br>Encoding data of document                                                                                                      | .encoding()    | `N` `P`         |                                                                                                                                                                                                                               |


### 3. Other methods

| Method description                                                                                        | Method name | Genres            | Extra parameters  |
|-----------------------------------------------------------------------------------------------------------|-------------|-------------------|-------------------|
| **HTML body:**<br> TEI XML body converted into HTML format using tag change function in tei2html_utils.py | .html()     | mandatory         |                   |
| **Text:**<br> TEI XML body as text                                                                        | .text()     | `A` `D` `N` `P`   |                   |
| **Genre:**<br> Identified genre of TEI XML                                                                | .genre()    | `A` `D` `N` `P`   |                   |
