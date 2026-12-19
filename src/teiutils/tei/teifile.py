import sys
from pathlib import Path
from io import TextIOWrapper
from datetime import datetime
from functools import partial, cache
from importlib import util as importlib_util

from bs4 import BeautifulSoup
from lxml.etree import RelaxNG, fromstring, XMLSyntaxError
from xml.dom.minidom import parseString as minidom_parseString
from yamale import make_schema, make_data, validate, YamaleError

from teiutils.tei.common.parsing_utils import get_tag
from teiutils.tei.html.tei2html import render_jinja_template
from teiutils.tei.common.text_functions import escape_html_and_normalise_whitespaces


class TEIFile:
    def __init__(self, path_or_fh: (str, Path, TextIOWrapper) = None, content: (str, bytes) = None,
                 validator: (False, None, str, Path, RelaxNG) = False,
                 genres_dir: (str, Path) = None, pass_error: bool = True,
                 excluded_tags: (str, Path, tuple, None) = None, no_data='NO_DATA', genre: (str, None) = None):  # TODO lehet force genre? A folksong és a poem között néha semmi strukturális különbség nincs
        """
        Serve metadata, HTML format, and body text of TEI XML file.
        Note: path_or_fh and content are mutually exclusive parameters.
        :param: path_or_fh: Path to TEI XML file (str/Path) or a file handle (e.g. STDIN) to read an XML file
        :param: content: TEI XML file as str or bytes
        :param: validator:
            * 1. False: Skip validation
            * 2. None: Create validator object from default RNG file
            * 3. str/Path: Create validator object from passed RNG filename
            * 4. RelaxNG: Already initialised RelaxNG validator object
        :param: pass_error: Determine if an exception should be raised (False) or not (True),
            when TEI XML validation does not passed without error.
        :param: excluded_tags:
            * str/Path: Path of YAML config file containing excluded tags - see the expected schema in
              validators/excluded_tags_schema.yaml
            * tuple: Manually defined tuple of tags as strings and/or tuples
              -> (tag_name, {attribute_name: attribute_value}). If empty list is passed, see None.
            * None: Default genre-specific excluded_tags are used.
        :param: no_data: Value returned by metadata functions if no result found.
        """
        # path_or_fh XOR content
        if (path_or_fh is None and content is None) or (path_or_fh is not None and content is not None):
            raise TypeError('Pass either path_or_fh=[filepath or filehandle] or content=[file content] not both!')
        elif path_or_fh is not None:
            if isinstance(path_or_fh, (str, Path)):
                self.filepath = Path(path_or_fh)
                self._tei_content = _read_file(self.filepath)
            elif hasattr(path_or_fh, 'read'):
                self.filepath = None
                self._tei_content = path_or_fh.read()  # We don't care if str or bytes is returned
        elif content is not None:
            self.filepath = None
            self._tei_content = content  # Can be either str or bytes

        # Validator possible options 1-4 in docstring
        if validator is not False:  # 2-4
            if isinstance(validator, (str, Path)) or validator is None:  # 2-3
                validator = create_tei_validator(validator)
            elif not isinstance(validator, RelaxNG):
                raise ValueError(f'validator value ({validator}) is not accepted type!')
            # else: pass  # 4: Already initialized validator object
            validate_tei_file(self._tei_content, pass_error, validator)

        self.soup = BeautifulSoup(self._tei_content, 'lxml-xml')  # This function takes str and bytes as well

        # Parse available genres directories (default and any extra provided)
        self._genres_dict = {}
        self._get_genre_apis(genres_dir=genres_dir)

        # Identify current tei_content's genre
        if genre is None:
            self.genre = self._check_tei_type()
        else:  # Use predefined genre
            self.genre = genre

        # Set api_dict from _genres_dict according to genre
        self.api_dict = self._genres_dict[self.genre]

        # Identify TEI level of current tei_content
        self.level = self._check_tei_level()

        # Metadata extractor functions by genre and no_data value
        _check_mandatory_meta_fields(self.api_dict['metadata_funcs'], self.api_dict['genre_name'])

        self.no_data = no_data

        # Default Jinja template for genre
        self.jinja_template = self.api_dict['html_template']

        # Tags defined by excluded_tags_handler will be excluded from the body tag of the TEI XML before extracting text
        self.excluded_tags = excluded_tags_handler(excluded_tags, self.api_dict['excluded_tags'])

        # Text extractor function by genre and level
        self.text = partial(self.api_dict['level_ident_paths'][self.level][1], tei_content=self._tei_content,
                            excluded_tags=self.excluded_tags)

        # HTML extractor function
        self.html = partial(render_jinja_template, teifile=self)

    @property
    def tei_str(self):
        if isinstance(self._tei_content, bytes):
            return self._tei_content.decode('UTF-8')  # Assumption, but all XML should be UTF-8 nowadays
        return self._tei_content

    @property
    def tei_bytes(self):
        if isinstance(self._tei_content, str):
            return self._tei_content.encode('UTF-8')  # Assumption, but all XML should be UTF-8 nowadays
        return self._tei_content

    def __getattr__(self, item):
        """Look up the required metadata function (item) for genre"""
        fun = self.api_dict['metadata_funcs'].get(item, None)
        if fun is None:
            raise AttributeError(f'Metadata function {item} is not defined for genre {self.genre} !')
        return partial(fun, soup=self.soup, filename=self.filepath, no_data=self.no_data)

    def _get_genre_apis(self, genres_dir=None, clean_import=False):
        if clean_import:
            self._genres_dict = {}

        if genres_dir is None:
            genres_dir = Path(__file__).parent / 'genres'
        elif isinstance(genres_dir, str) and not Path(genres_dir).is_dir():
            raise FileNotFoundError(f'Provided genres_dir {genres_dir} could not be found!')
        elif isinstance(genres_dir, Path) and not genres_dir.is_dir():
            raise FileNotFoundError('genres_dir argument must be None or pathlib.Path instance or a str representing an'
                                    ' existing directory!')
        # else: pass -> Ok!
        genres_dir = Path(genres_dir)  # Because we also allow string

        for genre_init_file in genres_dir.glob('*/__init__.py'):

            genre_name = genre_init_file.parent.name

            spec = importlib_util.spec_from_file_location(genre_name, genre_init_file)
            genre_api = importlib_util.module_from_spec(spec)
            spec.loader.exec_module(genre_api)

            self._genres_dict[genre_name] = genre_api.API_DICT

        if len(self._genres_dict) == 0:
            raise FileNotFoundError(f'Could not find any genre directories with __init__.py files in {genres_dir} !')

    def _check_tei_type(self):
        """
        Take whole XML content as BS4, traverse structure to check for genre identifying elements,
         returns genre type as a string.
        handled_genres should be altered to handle new structures in the future.
        """
        # Try a predefined XML path unique to each TEI format, if one is successful then it returns that genre name.
        for genre_name, genre_api_dict in self._genres_dict.items():
            for v in genre_api_dict['genre_ident_paths']:
                try:
                    get_tag(self.soup, v)
                    xml_type = genre_name
                    break
                except AttributeError:
                    pass
            else:  # Break out from both loops if breaking out the inner one
                continue  # Continue if the inner loop wasn't broken
            break  # Inner loop was broken, break the outer
        else:
            raise ValueError('Invalid XML or Unknown TEI type!')

        return xml_type

    def _check_tei_level(self):
        """
        Take whole XML content as BS4, traverse structure to check for TEI level identifying elements,
         returns level as an integer.
        handled_genres should be altered to handle new structures in the future.
        """
        for level_n, level_infos in self.api_dict['level_ident_paths'].items():
            for v in level_infos[0]:
                try:
                    get_tag(self.soup, v)
                    tei_level = level_n
                    break
                except AttributeError:
                    pass
            else:  # Break out from both loops if breaking out the inner one
                continue  # Continue if the inner loop wasn't broken
            break  # Inner loop was broken, break the outer
        else:
            raise ValueError('Invalid XML or Unknown TEI level!')

        return tei_level

    def convert_level(self, target_level, nlp_args):
        conversion_dict = self.api_dict.get('level_conversion_funcs')
        if conversion_dict is None:
            raise Warning('Given genre has no defined conversion functions in API_DICT.')

        conversion_func = conversion_dict.get((self.level, target_level))
        if conversion_func is None:
            raise Warning(f'Level {self.level} of {self.genre} has no defined conversion function to level '
                          f'{target_level} in API_DICT!')

        # TODO itt megcsináljuk az nlp_func-ot amit a

        soup = conversion_func(self.tei_str, nlp_args)

        # The toprettyxml() not handles newlines properly and we need an extra step top fix that
        xmlstr = minidom_parseString(soup.encode('UTF-8')).toprettyxml(encoding='UTF-8')
        xmlstr = '\n'.join(s for s in xmlstr.decode('UTF-8').splitlines() if s.strip())

        return xmlstr


def _read_file(filename: (str, Path)) -> bytes:
    """
    :param filename: path to be opened as binary.
    """
    try:
        with open(filename, 'rb') as fh:
            content_bytes = fh.read()
    except FileNotFoundError as err:
        raise type(err)(f'Could not find {filename} !').with_traceback(sys.exc_info()[2])

    return content_bytes


def create_tei_validator(validator_rng_file: (None, str, Path, RelaxNG) = None) -> RelaxNG:
    """
    Initialise a single TEI XML validator object (RelaxNG) which can be reused in batch processing.
    (The returned object cannot be pickled.)

    Public API function.

    Loads a TEI validator file and returns an initialised RelaxNG validator object.
    validator_rng_file:
        * None: Use the default RelaxNG validator file
        * str/Path: Use the passed custom RelaxNG validator file
        * RelaxNG: Already initialised validator object (e.g. in batch processing)
    """
    # 1. Already initialised validator object
    if isinstance(validator_rng_file, RelaxNG):
        return validator_rng_file

    # 2. None -> Use the default validator file
    if validator_rng_file is None:
        validator_rng_file = Path(__file__).resolve().parent / 'validators' / 'tei_all.rng'
    # 3. Use the passed custom validator file
    elif isinstance(validator_rng_file, (str, Path)):
        validator_rng_file = Path(validator_rng_file)
    else:
        raise AttributeError('Provided validator is not in accepted format (None, str, Path or RelaxNG object)!')

    tei_schema_bytes = _read_file(validator_rng_file)

    relaxng_doc = fromstring(tei_schema_bytes)  # This function takes str and bytes as well

    # Create RelaxNG object and return it
    return RelaxNG(relaxng_doc)


def validate_tei_file(str_tei: (str, bytes), pass_error: bool, validator: RelaxNG) -> bool:
    """
    Internal API function that takes an initialised validator <validator> as intput

    :params str_tei: Read TEI XML file as string or bytes
    :params pass_error: If set to False, invalid TEI breaks parsing
    :params validator: Initialised RelaxNG validator object
    """
    # Unlike BS4, lxml.etree raises XMLSyntaxError for invalid XML formats.
    try:
        xml_etree = fromstring(str_tei)  # This function takes str and bytes as well
    except XMLSyntaxError as err:
        if pass_error:  # If parse_error is set to True, error will be printed but code continues
            print(f'XML format error: {err}', file=sys.stderr)
            return False
        else:  # If parse_error is set to False, XMLSyntaxError is raised
            raise type(err)(f'XML format error: {err}').with_traceback(sys.exc_info()[2])

    try:
        validator.assert_(xml_etree)
    except AssertionError as err:
        if pass_error:  # If parse_error is set to True, error will be printed but code continues
            print(f'TEI validation error: {err}', file=sys.stderr)
            return False
        else:  # If parse_error is set to False, AssertionError is raised
            raise type(err)(f'TEI validation error: {err}').with_traceback(sys.exc_info()[2])

    return True


@cache
def _load_metadata_extraction_config(config_file):
    """
    :param: config_file: Validated extraction configuration data according to schema in
                          src/teiutils/validators/metadata_extraction_config_schema.yaml
    """
    if config_file is None:
        config_file = Path(__file__).resolve().parent / 'default_configs/mandatory_config.yaml'
    schema_filename = Path(__file__).resolve().parent / 'validators' / 'metadata_extraction_config_schema.yaml'
    config_data = load_and_validate(schema_filename, config_file)
    return config_data


def metadata_extractor(teifile: TEIFile, config_file: (str, Path), group_info: tuple, zip_name,
                       metadata_separator: str = ';'):
    """
    Extract metadata from TEIFile object using its attribute functions.

    :param: teifile: Initialised TEIFile object.
    :param: config_file: YAML file path where TEI metadata names and key-value format names are defined.
                          See 'configs' directory for example.
    :param: group_info: Tuple of metadata title and value pair to be added to metadata_pairs list as first element.
                         (e.g. portal_name="bbc.co.uk")
    :zip_path: False, or path of to include in metadata.
    :param: metadata_separator: Separator string to be applied on multi-value metadata.
    :return:
        * metadata_pairs: metadata key-value pairs form TEI XML (BeautifulSoup4 object) extracted using config_data
        parameters
        * meta_fields_to_annotate: strings to include in <head> tags at beginning of each document for Sketch Engine
        vertical XML format. e.g. title, subtitle, etc.
    """
    config_data = _load_metadata_extraction_config(config_file)  # Load config data (cached)

    metadata_pairs, meta_fields_to_annotate = [], []
    if group_info is not None:
        metadata_pairs.append((group_info[0], group_info[1]))  # E.g. portal_name="bbc.co.uk"

    # 1. Convert all metadata keys from TEI XML to Sketch Engine vertical XML format
    for metadata in config_data['metadata']:

        # 2. Run TEIFile function defined in config_data to extract metadata value
        metadata_fun = getattr(teifile, metadata['attribute'], None)
        if metadata_fun is None:
            raise AttributeError(f'Metadata attribute ({metadata["attribute"]}) not found in TEIFile object!')
        metadata_value = metadata_fun(sep=metadata_separator)

        # 3. Check if metadata value has content
        if metadata_value == '':
            # If string based metadata function returns empty string, convert to no_data value
            metadata_value = teifile.no_data
        metadata_pairs.append((metadata['title'], escape_html_and_normalise_whitespaces(metadata_value)))

        # 4. Collect tags to annotate as <head> tag in Sketch Engine vertical XML format output.
        if metadata.get('annotate', False) and metadata_value != teifile.no_data:
            meta_fields_to_annotate.append(metadata_value)

    # 5. If year_month section is provided in config file, create year and month string from date
    year_month_data = config_data.get('year_month')
    if year_month_data is not None:
        date_data_fun = getattr(teifile, year_month_data['attribute'], None)
        if date_data_fun is None:
            raise AttributeError(f'Metadata attribute ({year_month_data["attribute"]}) not found in TEIFile object!')
        date_data = date_data_fun()
        year_month = teifile.no_data  # Default value
        if date_data != teifile.no_data:
            date = datetime.strptime(date_data, year_month_data['format'])
            year_month = datetime.strftime(date, "%Y-%m")
        # Append year_month and year values to the list of attribute pairs of the doc tag
        metadata_pairs.append(('year_month', year_month))
        metadata_pairs.append(('year', year_month[:4]))

    # 6. If zip_name, add as metadata
    if zip_name is not None:
        metadata_pairs.append(('filepath', zip_name))

    return metadata_pairs, meta_fields_to_annotate


def _check_mandatory_meta_fields(meta_funcs_dict, genre):
    # Check for mandatory metadata functions
    mandatory_meta_fields = {'title', 'author', 'date_published', 'html_body'}
    missing = mandatory_meta_fields - meta_funcs_dict.keys()

    if len(missing) > 0:
        print(f'{genre} misses the following mandatory meta functions: {", ".join(missing)} !', file=sys.stderr)
        exit(1)


# @cache
def excluded_tags_handler(excluded_tags: (None, tuple, str, Path), genre_excluded_tags) -> tuple:
    """
    Normalize and return a tuple of tag name and attribute dict tuples to exclude
     (a tuple of tuples -> ((TAG_NAME, {ATTRIBUTE: VALUE}), ...) )
    The return value of this function is cached to make batch processing faster
    """

    # 1. Use the genre's default
    if excluded_tags is None:
        excluded_tags = genre_excluded_tags
    # 2. Read the definitions from file and validate the schema
    elif isinstance(excluded_tags, (str, Path)):
        schema = Path(__file__).resolve().parent / 'validators' / 'excluded_tags_schema.yaml'
        excluded_tags_path = Path(excluded_tags)
        if not excluded_tags_path.is_file():
            raise FileNotFoundError(f'The value of excluded_tags ({excluded_tags}) is not a valid path'
                                    f' to an exsisting file!')

        config_data = load_and_validate(schema, excluded_tags_path)
        excluded_tags_data = config_data['excluded_tags']
        # Create list of name and attributes (as dict) tuples of tags to exclude when parsing XML with BeautifulSoup4
        excluded_tags = tuple([(elem['name'], {attr['attr_name']: attr['attr_value'] for attr in elem.get('attrs', {})})
                               for elem in excluded_tags_data])
    # 3. Use the predefined tuple and return it
    elif isinstance(excluded_tags, tuple):
        normalized_excluded_tags = []
        for excluded_tag in excluded_tags:
            # Excluded tag is string of tag name
            if isinstance(excluded_tag, str):
                normalized_excluded_tags.append((excluded_tag, {}))
            # Excluded tag is tuple of tag name and tag attribute dict
            elif isinstance(excluded_tag, tuple) and len(excluded_tag) == 2 and isinstance(excluded_tag[0], str) \
                    and isinstance(excluded_tag[1], dict):
                normalized_excluded_tags.append(excluded_tag)
            else:
                raise ValueError("Invalid excluded_tags tuple format. Accepted formats for tuple items: "
                                 "\n * ('tag name', {'tag attribute name', 'tag attribute value'})"
                                 "\n * 'tag name'")
    else:
        raise TypeError(f'The parameter excluded_tags is not the expected type (None, tuple, str, Path):'
                        f' {type(excluded_tags)} !')

    return excluded_tags


def load_and_validate(schema_fname, fname, strict=True):
    """
    Load and validate YAML schema from defined schema filename and YAML filename.
    """
    # Load schema and data
    config_schema = make_schema(schema_fname)
    data = make_data(fname)

    # Validate
    try:
        validate(config_schema, data, strict)
    except YamaleError as e:
        for result in e.results:
            print(f'Error validating data {result.data} with {result.schema}:', file=sys.stderr)
            for error in result.errors:
                print('', error, sep='\t', file=sys.stderr)
        exit(1)
    return data[0][0]
