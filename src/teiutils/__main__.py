from os import cpu_count
from pathlib import Path
from itertools import chain
from argparse import ArgumentTypeError, ArgumentParser, RawTextHelpFormatter

from teiutils.API import spl, vertical, html, validate, jsonl, transform_level


def int_greater_than_1(string):
    try:
        val = int(string)
    except ValueError:
        val = -1  # Intentional bad value if value can not be converted to int()

    if val <= 1:
        raise ArgumentTypeError(f'{string} is not an int > 1!')

    return val


def main():

    parser = ArgumentParser(description='Extract data from or convert TEI-XML files.',
                            formatter_class=RawTextHelpFormatter)

    # Get the mode of processing and the input
    parser.add_argument('process_mode', choices=['validate', 'spl', 'vertical', 'html', 'transform'])

    parser.add_argument('-i', '--input', dest='input', default='-',
                        help='Input filepath [.txt file of filepaths to process, a single TEI XML,'
                             ' or a .zip of TEI XMLs] or path to directory containing .zip and TEI XML files.')
    # Required arguments
    parser.add_argument('-o', '--output', dest='output', required=False,
                        help='Filename for SPL and vertical output. Folder where outputs will be written for HTML. Pass'
                             '"-" for printing to STDOUT.')

    parser.add_argument('--nlp', dest='nlp_lib', required=False, choices=['emtsv', 'spacy'])

    # Optional arguments
    parser.add_argument('-r', '--rng-validator', dest='validator_file', required=False, type=str,
                        help='Validator .rng file path.')
    parser.add_argument('-u', '--emtsv-url', dest='emtsv_server', required=False, type=str)
    parser.add_argument('-s', '--spacy-model', dest='spacy_model', required=False, type=str,
                        help='Name of spacy model to be used. Default is en_core_web_sm')
    parser.add_argument('-e', '--excluded-tags', dest='excluded_tags', required=False, type=str,
                        help='TEI-XML tags to be excluded when extracting text.')
    parser.add_argument('-c', '--config-file', dest='config_file', required=False, type=str,
                        help='Extraction configuration for vertical API.')
    parser.add_argument('-g', '--group-name', dest='group_name', required=False, type=str)
    parser.add_argument('-t', '--group-title', dest='group_title', required=False, type=str)
    parser.add_argument('-d', '--group-name-is-dir', dest='group_name_is_dir', required=False, type=bool)
    parser.add_argument('-z', '--use-zip-name', dest='use_zip_name', required=False, type=bool)
    parser.add_argument('-ip', '--include-path', dest='include_path', required=False, type=bool,
                        help='Include zipname:filepath in metadata of vertical or jsonl format if input is zipfile.')
    parser.add_argument('-p', '--no-of-processes', dest='no_of_processes', type=int_greater_than_1, nargs='?',
                        const=cpu_count(), default=1, help='Process in parallel in N process', metavar='N')
    parser.add_argument('-m', '--metadata-separator', dest='metadata_separator', required=False,
                        help='Character to separate string based multi-part metadata sections with.')
    parser.add_argument('-j', '--jinja-template', dest='jinja_template', required=False,
                        help='Path to Jinja2 template to use for HTML rendering.')
    parser.add_argument('-l', '--target-level', type=int, dest='target_level', required=False,
                        help='TEI level to tranform input into')
    parser.add_argument('--msd', dest='msd', required=False, default='ud', help='EMTSV process type.')
    parser.add_argument('--genre', dest='genre', required=False, help='Force genre.')
    parser.add_argument('--tokenzie_locally', type=bool, dest='tokenzie_locally', required=False,
                        help='If using vertical output generation API, local tokenization is possible with the quntoken package.')

    stdin_group = parser.add_mutually_exclusive_group(required=False)
    stdin_group.add_argument('-sx', '--stdin-xml', dest='stdin_xml', action='store_true')
    stdin_group.add_argument('-st', '--stdin-txt', dest='stdin_txt', action='store_true')

    args = parser.parse_args()

    # Arguments required to determine the format of the stdin input.
    # stdin_xml: Stdin interpreted as TEI XML filehandle.
    # stdin_txt: Stdin interpreted as text file with each line as path to TEI XML file.
    stdin_arguments = ['stdin_xml', 'stdin_txt']

    # Lookup table for deciding api function to use and arguments required.
    mode_lookup = {'validate': {'func': validate,
                                'required_args': [],
                                'optional_args': ['validator_file', 'genre']},
                   'spl': {'func': spl,
                           'required_args': ['nlp_lib', 'output'],
                           'optional_args': ['emtsv_server', 'spacy_model', 'genre']},
                   'vertical': {'func': vertical,
                                'required_args': ['nlp_lib', 'output'],
                                'optional_args': ['config_file', 'emtsv_server', 'spacy_model', 'no_of_processes',
                                                  'group_title', 'group_name', 'group_name_is_dir', 'use_zip_name',
                                                  'metadata_separator', 'include_path', 'genre', 'tokenzie_locally']},
                   'jsonl': {'func': jsonl,
                             'required_args': ['output'],
                             'optional_args': ['main_input', 'output_filename', 'stdin_format',
                                               'config_file', 'group_title', 'group_name', 'group_name_is_dir',
                                               'use_zip_name', 'metadata_separator', 'include_path', 'genre']},
                   'html': {'func': html,
                            'required_args': ['output'],
                            'optional_args': ['jinja_template', 'genre']},
                   'transform': {'func': transform_level,
                                 'required_args': ['output', 'nlp_lib', 'target_level'],
                                 'optional_args': ['msd', 'emtsv_server', 'spacy_model', 'genre']}
                   }

    # Lookup api function to be used
    process_mode = args.process_mode
    api_func = mode_lookup[process_mode]['func']
    # Lookup arguments that are required for given api function
    required_args = mode_lookup[process_mode]['required_args']

    # Check that all required arguments were passed
    if any(getattr(args, param) is None for param in required_args):
        raise ValueError(f'Required arguments for "{process_mode}" process mode are {required_args} !')

    # Create dictionary of optional arguments
    optional_args = mode_lookup[process_mode]['optional_args']
    passed_arguments = {}
    for argument in chain(required_args, optional_args):
        passed_arg = getattr(args, argument)
        if passed_arg is not None:
            passed_arguments[argument] = passed_arg

    # Excluded tags goes optionally everywhere except when validating
    excluded_tags = getattr(args, 'excluded_tags')
    if excluded_tags is not None:
        if process_mode == 'validate':
            raise ArgumentTypeError('Validate mode does not take "excluded_tags" argument!')
        passed_arguments['excluded_tags'] = excluded_tags

    # Add stdin_format argument if passed.
    for argument in stdin_arguments:
        passed_arg = getattr(args, argument)
        if passed_arg:
            passed_arguments['stdin_format'] = argument
            break
    else:
        # If no stdin_format argument is passed and no input file is provided.
        if getattr(args, 'input') == '-':
            raise ValueError(f'No input provided and stdin format not specified. Either provide input file, or define '
                             f'stdin format as "stdin_xml" or "stdin_txt".')

    # Check if output folder exists if mode is HTML, change 'output' argument to 'output_filename' or 'output_folder'
    # depending on process_mode.
    output_value = passed_arguments.pop('output', None)
    if args.process_mode != 'validate':
        if args.process_mode == 'html':
            if not Path(output_value).is_dir():
                raise ValueError(f'{args.output} is not a valid directory! Provide existing output directory'
                                 f' where HTML files can be saved!')
            output_argument = 'output_folder'
        else:
            output_argument = 'output_filename'

        passed_arguments[output_argument] = output_value

    # Hide NLP arguments in dict
    nlp_args = {}
    for nlp_arg in {'nlp_lib', 'emtsv_server', 'spacy_model', 'msd', 'tokenzie_locally'}:
        nlp_arg_val = passed_arguments.pop(nlp_arg, None)
        if nlp_arg_val is not None:
            nlp_args[nlp_arg] = nlp_arg_val
    passed_arguments['nlp_args'] = nlp_args

    api_func(main_input=args.input, **passed_arguments)


if __name__ == '__main__':
    main()
