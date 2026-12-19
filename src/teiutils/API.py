import json
from pathlib import Path
from zipfile import ZipFile
from typing import Literal
from itertools import chain, repeat
from lxml.etree import XMLSyntaxError, RelaxNG

from teiutils.batch_processing_functions import input_content_iterator, OpenFileOrSTDStreams, detect_output_type
from teiutils.nlp.nlp_functions import vertical_lines_generator, spl_document, setup_annotator_fun
from teiutils.tei.teifile import TEIFile, validate_tei_file, create_tei_validator, metadata_extractor


def spl(main_input, output_filename: (str, Path), nlp_args: dict = None, excluded_tags: (str, Path, tuple, None) = None,
        stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None, genre: (str, None) = None):
    """
    Create sentence per line (SPL) output for the input TEI XMLs.
    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: output_filename: Filepath to write spl output to ('-' for STDOUT).
    :param: nlp_args: Dictionary of arguments to determine NLP function and pass to NLP function as arguments.
        - nlp_lib: 'emtsv' for Hungarian or 'spacy' for English/other.
        - msd: 'xpos' or 'ud'
        if nlp_lib is 'emtsv':
            - emtsv_server: REST API URL endpoint of emtsv.
        if nlp_lib is 'spacy':
            - spacy_model: SpaCy model to use, must be installed previously in the virtual environment.
    :param: excluded_tags:
        * str/Path: Path of YAML config file containing excluded tags - find schema in
          validators/excluded_tags_schema.yaml
        * tuple: Manually defined tuple of tag name and attribute dict tuples ->
          (tag_name, {attribute_name: attribute_value}).
          If empty tuple is passed, nothing will be removed from the XML body.
        * None: Default genre-specific excluded_tags are used.
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stind_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    :param: genre: String to force genre identification. If None, genre identification is automatic.
    """
    paragraph_to_spl_fun = setup_annotator_fun('spl', nlp_args)

    with OpenFileOrSTDStreams(output_filename, 'w', encoding='UTF-8') as output_fh:
        # 1. Create iterator
        teifile_input_iterator = input_content_iterator(main_input, stdin_format)
        # 2. Peek into the iterator
        last_document = next(teifile_input_iterator, None)
        # 3. Process all documents except the last one
        for curr_document in teifile_input_iterator:
            # 3a. Process the previous document
            spl_document_lines = spl_document(TEIFile(content=last_document[0],
                                                      excluded_tags=excluded_tags,
                                                      genre=genre).text(as_list=True),
                                              paragraph_to_spl_fun)
            # 3b. Write the output lines to the file handle
            output_fh.writelines(chain.from_iterable(zip(spl_document_lines, repeat('\n'))))
            # 3c. Write two empty lines after each document except the last one
            print(end='\n\n', file=output_fh)
            # 3d. Update the pointer to the previous document
            last_document = curr_document

        # 4. Process the last document without putting empty lines after it
        if last_document is not None:
            spl_document_lines = spl_document(TEIFile(content=last_document[0],
                                                      excluded_tags=excluded_tags,
                                                      genre=genre).text(as_list=True),
                                              paragraph_to_spl_fun)
            output_fh.writelines(chain.from_iterable(zip(spl_document_lines, repeat('\n'))))


def vertical(main_input, output_filename: (str, Path), nlp_args: dict,
             excluded_tags: (str, Path, tuple, None) = None,
             stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None, config_file: (str, Path) = None,
             no_of_processes: int = 1, group_title: str = None, group_name: str = None,
             group_name_is_dir: bool = False, use_zip_name: bool = False, metadata_separator: str = ';',
             include_path: bool = False, genre: (str, None) = None):
    """
    Converting TEI XML documents into Sketch Engine vertical format
     (see: https://www.sketchengine.eu/my_keywords/vertical/ ).

    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: output_filename: Filepath to write spl output to ('-' for STDOUT).
    :param: nlp_args: Dictionary of arguments to determine NLP function and pass to NLP function as arguments.
        - nlp_lib: 'emtsv' for Hungarian or 'spacy' for English/other.
        - msd: 'xpos' or 'ud'
        if nlp_lib is 'emtsv':
            - emtsv_server: REST API URL endpoint of emtsv.
        if nlp_lib is 'spacy':
            - spacy_model: SpaCy model to use, must be installed previously in the virtual environment.
    :param: excluded_tags:
        * str/Path: Path of YAML config file containing excluded tags - find schema in
          validators/excluded_tags_schema.yaml
        * tuple: Manually defined tuple of tag name and attribute dict tuples ->
          (tag_name, {attribute_name: attribute_value}).
          If empty tuple is passed, nothing will be removed from the XML body.
        * None: Default genre-specific excluded_tags are used.
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stdin_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    :param: config_file: YAML file path where TEI metadata names and key-value format names are defined.
        See 'configs' directory for example.
    :param: no_of_processes: int: Default 1 for processing paragraphs.
        * Value larger than 1: use multiprocessing
        * 1: run single process
    :param: group_title: Name of optional metadata field to be added (e.g. portal_name)
    :param: group_name: Value to be used as the value of group_title. Default is None.
    :param: group_name_is_dir:
        * False: group_name is a normal string
        * True: the subdirectory of group_name extracted from path directory will be used as value of group_title.
        This allows using subdirectories as group_name in following scenario:
            directory (passed as group_name to API)
            └ subdirectory
                └ .xml
                └ .xml
                └ ...
            └ subdirectory
                └ .xml
                └ .xml
                └ ...
    :param: use_zip_name: Default: False. If set to True, group_name automatically becomes the ZIP file's group_name
        where applicable.
    :param: metadata_separator: Separator string to be applied on multi-value metadata.
    :param: include_path: If True and main_input is a ZIP file, then include metadata containing ZIP name and filepath
    :param: genre: String to force genre identification. If None, genre identification is automatic.
    """
    paragraph_annotator_func = setup_annotator_fun('vertical', nlp_args)

    with OpenFileOrSTDStreams(output_filename, 'w', encoding='UTF-8') as output_fh:
        # Iterate files or inputs
        for content, group_info, filepath, zip_name in \
                input_content_iterator(main_input, stdin_format, group_title, group_name, group_name_is_dir,
                                       use_zip_name, include_path):

            teifile = TEIFile(content=content, excluded_tags=excluded_tags, genre=genre)
            # Extract metadata defined in config_data from TEI XML and create <doc> line
            metadata_pairs, meta_fields_to_annotate = metadata_extractor(teifile, config_file, group_info,
                                                                         zip_name, metadata_separator)

            paragraphs_list = teifile.text(as_list=True)
            output_lines = vertical_lines_generator(metadata_pairs, meta_fields_to_annotate, paragraphs_list,
                                                    paragraph_annotator_func, no_of_processes, filename=filepath)
            output_fh.writelines(chain.from_iterable(zip(output_lines, repeat('\n'))))


def jsonl(main_input, output_filename: (str, Path), excluded_tags: (str, Path, tuple, None) = None,
          stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None, config_file: (str, Path) = None, group_title: str = None,
          group_name: str = None, group_name_is_dir: bool = False, use_zip_name: bool = False,
          metadata_separator: str = ';', include_path=False, genre: (str, None) = None):
    """
    Write metadata and text of TEI XML file as one line JSON into a file (JSONL).

    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: output_filename: Filepath to write spl output to ('-' for STDOUT).
    :param: excluded_tags:
        * str/Path: Path of YAML config file containing excluded tags - find schema in
          validators/excluded_tags_schema.yaml
        * tuple: Manually defined tuple of tag name and attribute dict tuples ->
          (tag_name, {attribute_name: attribute_value}).
          If empty tuple is passed, nothing will be removed from the XML body.
        * None: Default genre-specific excluded_tags are used.
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stind_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    :param: config_file: YAML file path where TEI metadata names and key-value format names are defined.
        See 'configs' directory for example.
    :param: group_title: Name of optional metadata field to be added (e.g. portal_name)
    :param: group_name: Value to be used as the value of group_title. Default is None.
    :param: group_name_is_dir:
        * True: group_name is a normal string
        * False: the subdirectory of group_name extracted from path directory will be used as value of group_title.
        This allows using subdirectories as group_name in following scenario:
            directory (passed as group_name to API)
            └ subdirectory
                └ .xml
                └ .xml
                └ ...
            └ subdirectory
                └ .xml
                └ .xml
                └ ...
    :param: use_zip_name: Default: False. If set to True, group_name automatically becomes the ZIP file's group_name
        where applicable.
    :param: metadata_separator: Separator string to be applied on multi-value metadata.
    :param: include_path: If True and main_input is a ZIP file, then include metadata containing ZIP name and filepath
    :param: genre: String to force genre identification. If None, genre identification is automatic.
    """

    with OpenFileOrSTDStreams(output_filename, 'w', encoding='UTF-8') as output_json_fh:

        # Iterate files or inputs
        for content, group_info, filepath, zip_name in input_content_iterator(main_input, stdin_format, group_title,
                                                                              group_name, group_name_is_dir,
                                                                              use_zip_name, include_path):

            teifile = TEIFile(content=content, excluded_tags=excluded_tags, genre=genre)

            metadata_pairs, _ = metadata_extractor(teifile, config_file, group_info, zip_name, metadata_separator)
            # We explicitly do not add any metadata to the text
            json_line_dictionary = dict(metadata_pairs)
            json_line_dictionary.update({'text': teifile.text()})

            json_record = json.dumps(json_line_dictionary, ensure_ascii=False)
            print(json_record, file=output_json_fh)


def html(main_input, output_folder: (str, Path) = None, excluded_tags: (str, Path, tuple, None) = None,
         stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None, jinja_template=None, genre: (str, None) = None):
    """
    Convert TEI XML documents into HTML format.

    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: output_folder: Path to directory where converted HTML files are saved. Default is current working directory.
    :param: excluded_tags:
        * str/Path: Path of YAML config file containing excluded tags - find schema in
          validators/excluded_tags_schema.yaml
        * tuple: Manually defined tuple of tag name and attribute dict tuples ->
          (tag_name, {attribute_name: attribute_value}).
          If empty tuple is passed, nothing will be removed from the XML body.
        * None: Default genre-specific excluded_tags are used.
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stdin_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    :param: jinja_template: Jinja template. If None, default TEIFile.jinja_template is used.
    :param: genre: String to force genre identification. If None, genre identification is automatic.
    """
    if output_folder is None:
        output_folder = Path.cwd()
    for content, _, filename, _ in input_content_iterator(main_input, stdin_format):
        write_path = Path(output_folder) / f'{filename}.html'

        with open(write_path, 'w', encoding='UTF-8') as out_fh:
            teifile = TEIFile(content=content, excluded_tags=excluded_tags, genre=genre)
            out_fh.write(teifile.html(template=jinja_template))


def validate(main_input, validator_file: (None, str, Path, RelaxNG) = None,
             stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None):
    """
    Validate TEI XML document. Default validator file:
    https://tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng

    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: validator_file:
        * None: Create validator object from the default RelaxNG validator file
        * str/Path: Create validator object from the passed custom RelaxNG validator file
        * RelaxNG: Use the already initialised validator object (e.g. in batch processing)
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stind_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    """
    validator = create_tei_validator(validator_file)
    for tei_as_bytes, _, filename, _ in input_content_iterator(main_input, stdin_format):
        try:
            validate_tei_file(tei_as_bytes, pass_error=False, validator=validator)
            print('OK')
        except AssertionError as e:
            print(e)
        except XMLSyntaxError as e:
            print(e)


def transform_level(main_input, target_level: int, output_file_or_dir: (str, Path), nlp_args: dict,
                    excluded_tags: (str, Path, tuple, None) = None,
                    stdin_format: Literal[None, 'stdin_xml', 'stdin_txt'] = None,
                    genre: (str, None) = None):
    """
    Produce linguistically annotated version of main_input. Level functions are defined in genre directories.
    :param: main_input:
        * TEI XML file
        * ZIP file containing TEI XML files
        * TXT file containing paths to TEI XML files
        * STDIN ('-') interpreted as TEI XML file or TXT file containing paths to TEI XML files
    :param: target_level: Integer of level to transform input into. Levels are defined in genre directories.
    :param: output_file_or_dir: Path to output file or directory.
    :param: nlp_args: Dictionary of arguments to determine NLP function and pass to NLP function as arguments.
        - nlp_lib: 'emtsv' for Hungarian or 'spacy' for English/other.
        - msd: 'xpos' or 'ud'
        if nlp_lib is 'emtsv':
            - emtsv_server: REST API URL endpoint of emtsv.
        if nlp_lib is 'spacy':
            - spacy_model: SpaCy model to use, must be installed previously in the virtual environment.
    :param: excluded_tags:
        * str/Path: Path of YAML config file containing excluded tags - find schema in
          validators/excluded_tags_schema.yaml
        * tuple: Manually defined tuple of tag name and attribute dict tuples ->
          (tag_name, {attribute_name: attribute_value}).
          If empty tuple is passed, nothing will be removed from the XML body.
        * None: Default genre-specific excluded_tags are used.
    :param: stdin_format: If not None, decides main_input must be '-' (STDIN)
        * stdin_txt: STDIN is interpreted as TXT file
        * stdin_xml: STDIN is interpreted as TEI XML file
    :param: genre: String to force genre identification. If None, genre identification is automatic.
    """

    main_input = Path(main_input)
    output_file_or_dir = Path(output_file_or_dir)
    output_type = detect_output_type(output_file_or_dir)

    # Put output to ZIP
    if output_type == 'ZIP':
        if main_input.suffix.lower() == '.xml' or (str(main_input) == '-' and stdin_format == 'stdin_xml'):
            raise ValueError(f'Cannot create directory from XML (even from STDIN)!')
        with ZipFile(output_file_or_dir, 'w') as out_zip_fh:
            for content, _, filepath, zip_name in input_content_iterator(main_input, stdin_format,
                                                                         include_the_path=True):
                # If input not comes from ZIP use the relative path else filepath encodes the path inside the ZIP
                if zip_name is None:
                    filepath = main_input.relative_to(filepath)
                teifile = TEIFile(content=content, excluded_tags=excluded_tags, genre=genre)
                xmlstr = teifile.convert_level(target_level, nlp_args)
                out_zip_fh.writestr(filepath, xmlstr)
    elif output_type == 'DIR':
        if main_input.suffix.lower() == '.xml' or (str(main_input) == '-' and stdin_format == 'stdin_xml'):
            raise ValueError(f'Cannot create directory from XML (even from STDIN)!')
        for content, _, filepath, zip_name in input_content_iterator(main_input, stdin_format,
                                                                     include_the_path=True):
            # If input does not come from ZIP use the relative path else filepath encodes the path inside the ZIP
            # (we concatenate it to the output dir)
            if zip_name is None:
                out_file_path = output_file_or_dir / main_input.relative_to(filepath)
            else:
                out_file_path = output_file_or_dir / filepath
            with OpenFileOrSTDStreams(out_file_path, 'w', encoding='UTF-8') as out_fh:
                teifile = TEIFile(content=content, excluded_tags=excluded_tags)
                xmlstr = teifile.convert_level(target_level, nlp_args)
                print(xmlstr, file=out_fh)

    elif output_type in {'STDOUT', 'XML'}:
        main_input = Path(main_input)
        if main_input.suffix in {'.txt', '.zip'} or main_input.is_dir() or \
                (str(main_input) == '-' and stdin_format != 'stdin_xml'):
            # TXT (even STDIN), ZIP, DIR  -> STDOUT, XML
            raise ValueError(f'Cannot create XML or write to STDOUT from TXT (even from STDIN), ZIP, or Directory!')

        # STDIN, XML -> STDOUT, XML
        # We take only one file!
        input_content = input_content_iterator(main_input, stdin_format)
        first = next(input_content, None)
        if first is None or next(input_content, None) is not None:
            raise NotImplementedError(f'STDOUT level transform only available for one input file!')

        # Process it and write it to the output stream (xml, or STDOUT)
        with OpenFileOrSTDStreams(output_file_or_dir, 'w') as out_fh:
            teifile = TEIFile(content=first[0], excluded_tags=excluded_tags)
            xmlstr = teifile.convert_level(target_level, nlp_args)
            print(xmlstr, file=out_fh)
    else:
        raise NotImplementedError(f'<{output_type}> is not a handled output type!')
