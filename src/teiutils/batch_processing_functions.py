import sys
from pathlib import Path
from zipfile import ZipFile
from collections import Counter


def _handle_group_info(group_name, group_title):
    group_info = None
    if group_title is not None:
        group_info = (group_title, group_name)
    return group_info


def _extract_group_name_part_from_path(input_path, group_name, group_name_is_dir):
    """
    Subdirectory name extractor.
    """
    if group_name is not None and group_name_is_dir:
        input_path_parts = input_path.parts
        len_input_path_parts = len(input_path_parts)
        for i, part in enumerate(input_path_parts, start=1):
            # If group_name is found as not the last part extract subdirectory of group_name and use it as group_name
            if part == group_name and i != len_input_path_parts:
                group_name = input_path_parts[i + 1]
                break
        else:
            raise IndexError(f'Group name ({group_name}) could not be found in input_path ({input_path}) !')

    return group_name


def _xml_yield(input_path: Path, group_name: (str, None), group_name_is_dir: bool, group_title, use_zip_name: bool,
               include_the_path=False):
    """
    Yield
     - Content of XML file as bytes
     - Group name according to definition
     - Stem of passed file name

    :param: input_path: Path object pointing to the XML.
    :param: group_name: Group name to be used as value of group title metadata.
    :param: group_name_is_dir: If True, group_name will be the parent directory of subdirectories to be used as
     new group_name.
    :param: _: use_zip_name is omitted as XML file is not part of a ZIP file.

    :returns: iterator => (XML file content as bytes, group name, stem of passed file name)
    """
    _ = use_zip_name, include_the_path
    group_name = _extract_group_name_part_from_path(input_path, group_name, group_name_is_dir)
    group_info = _handle_group_info(group_name, group_title)
    with open(input_path, 'rb') as xml_fh:
        content = xml_fh.read()
    yield content, group_info, input_path, None


def _zip_yield(input_path: Path, group_name: (str, None), group_name_is_dir: bool, group_title, use_zip_name: bool,
               include_the_path: bool = False):
    """
    Yield
     - Content of XMLs from zip archive file as bytes
     - Group name according to definition
     - Stem of XML file name
     - zipfile:archivepath format filename

    :param: input_path: Path object pointing to ZIP file containing XMLs.
    :param: group_name: Group name to be used as value of group title metadata.
        * True: Take filename of ZIP file and yield as group_name
        * str: Use passed string as group_name
        * None: Return None for group_name, no group name used
    :param: group_title: Metadata label for group name.
    :param: group_name_is_dir: If True, group_name will be the parent directory of subdirectories to be used
        as new group_name.
    :param: use_zip_name: If True, name of the ZIP file containing XMLs is used as group name.
    :param: include_the_path: If True, include the path of the passed file.

    :returns: iterator => (XML file content as bytes, group name, stem of passed file name)
   """

    with ZipFile(input_path) as zip_fh:
        # 1. Group name is name of ZIP file.
        if use_zip_name:
            group_name = input_path.stem
        # 2. Group name is subdirectory from path of original group_name
        else:
            group_name = _extract_group_name_part_from_path(input_path, group_name, group_name_is_dir)

        for inside_filepath in zip_fh.namelist():
            if inside_filepath.endswith('.xml'):
                with zip_fh.open(inside_filepath) as fh:  # Open as binary file
                    content = fh.read()
                if include_the_path:
                    zip_name = f'{input_path.name}:{str(inside_filepath)}'
                else:
                    zip_name = None

                group_info = _handle_group_info(group_name, group_title)

                yield content, group_info, Path(inside_filepath), zip_name


def _txt_yield(input_path_or_txt_content: (Path, bytes), group_name: (str, None), group_name_is_dir: bool,
               group_title: (str, None), use_zip_name: bool, include_the_path: bool = False):
    """
    Processes text files containing path per line to XML or ZIP file.
    Recursively calls input_content_iterator on paths found within text file.
    Yield (as defined in input_content_iterator)
     - Content the underlying file as bytes
     - Group name according to definition
     - Stem of the underlying file name
     - None for zip_name (no zip file)

    :param: input_path_or_txt_content: Path object pointing to a TXT file containing XML or ZIP files or txt file read
        in as str from STDIN.
    :param: group_name: Group name to be used as value of group title metadata.
    :param: group_title: Metadata label for group name.
    :param: group_name_is_dir: If True, group_name will be the parent directory of subdirectories to be used
        as new group_name.
    :param: use_zip_name: If True, name of the ZIP file containing XMLs is used as group name.
    :param: include_the_path: If True, include the path of the passed file.
    :returns: iterator => (file content, group name, file name)
    """

    error_paths = []

    # TXT file is read as string as lines are passed to pathlib.Path() which takes strings only
    if isinstance(input_path_or_txt_content, Path):
        with open(input_path_or_txt_content, encoding='UTF-8') as txt_fh:
            lines_count = Counter([line.strip() for line in txt_fh])
            for path, count in lines_count.most_common():
                if count > 1:
                    error_paths.append((path, count))
                elif len(error_paths) > 0:
                    error_paths_string_summary = "\n".join([" X ".join(error_path) for error_path in error_paths])
                    raise ValueError(f'Paths found more than once in input TXT file: '
                                     f'{error_paths_string_summary}')
                else:
                    break
            for path in lines_count.keys():
                yield from _input_iterator_rec(Path(path.strip()), group_name, group_name_is_dir, group_title,
                                               use_zip_name, include_the_path)
    # input_path_or_txt_content is interpreted as .txt file contents and each line as a path to a TEI XML or zip.
    else:
        for path in input_path_or_txt_content:
            yield from _input_iterator_rec(Path(path.strip()), group_name, group_name_is_dir, group_title, use_zip_name,
                                           include_the_path)


handling_fun_lookup = {'.xml': _xml_yield,
                       '.zip': _zip_yield,
                       '.txt': _txt_yield}


def _input_iterator_rec(input_path, group_name: (str, None), group_title: (str, None), group_name_is_dir: bool,
                        use_zip_name: bool, include_the_path: bool):
    """
    Main function that takes input_path and creates a generator that yields either a file path
     or the read content of a passed file.

    :param: input_path:
        * Directory of .xml or .zip files
        * .zip file of .xml files
        * .txt file of .xml/.zip file paths per line
        * stdin file handle
    :param: group_name: Parent directory or zipfile name.
    :param: group_title: Metadata label for group name.
    :param: group_name_is_dir: If True, group_name will be the parent directory of subdirectories to be used
     as new group_name.
    :param: use_zip_name: If True, name of the ZIP file containing XMLs is used as group name.
    :param: include_the_path: If True, include the path of the passed file.

    :returns: iterator => (file content, group name, file name)
    """
    # 1. Directory with files or directories in it
    if input_path.is_dir():
        # 1a. Recursively list all files (must filter in the next step as brace expansion is not possible here)
        for file_path in input_path.glob('**/*'):
            if file_path.suffix in handling_fun_lookup:
                # 1b. Yield results of the appropriate handling function
                yield from handling_fun_lookup[file_path.suffix](file_path, group_name, group_title, group_name_is_dir,
                                                                 use_zip_name, include_the_path)
    # 2. File with the appropriate extension
    elif input_path.is_file() and input_path.suffix in handling_fun_lookup:
        # 2a. Yield results of the appropriate handling function
        yield from handling_fun_lookup[input_path.suffix](input_path, group_name, group_title, group_name_is_dir,
                                                          use_zip_name, include_the_path)
    # 3. Unknown file extension and not a directory
    else:
        raise Warning(f'Wrong input {input_path}! Path is not a directory or a file, or does not corresponds to'
                      f' the following formats: {list(handling_fun_lookup.keys())} !')


def input_content_iterator(input_path, stdin_format: (None, str) = None, group_title=None,
                           group_name: (str, None) = None, group_name_is_dir: bool = False, use_zip_name: bool = False,
                           include_the_path: bool = False):
    """
    A generator function that yields content from either a file path or standard input (stdin),
     based on the input parameters. It handles different formats, such as text (if input is .txt file it will read each
     line as filepath), ZIP or XML, and allows for the organization of content into groups.

    :param: input_path : str
        The path to the input file or '-' if input is to be read from stdin.
    :param: stdin_format : str, optional
        Specifies the format when reading from stdin. Options are 'stdin_xml' or 'stdin_txt'. Default is None.
    :param: group_title : str, optional
        A title for the group of contents being processed. Default is None.
    :param: group_name : str, optional
        The name of the group or directory to be used for organizing the content. If set to None, no group is used.
         Default is None.
    :param: group_name_is_dir : bool, optional
        If True, treats group_name as a directory containing subdirectories. If set to True, group_name must be
         provided. Default is False.
    :param: use_zip_name : bool, optional
        If True, the zip name will be used to organize content when handling zip files. Default is False.
    :param: include_the_path : bool, optional
        If True, includes the file path in the yielded output. Default is False.

    Yields:
    -------
    tuple
        Four elements: Input file or stdin content, group_name, file_path if applicable, zip file name if appicable
    """

    if group_name_is_dir and group_name is None:
        raise TypeError('Variable group_name missing! If group_name_is_dir is set to True, subdirectories of group_name'
                        ' are used as group group_name.').with_traceback(sys.exc_info()[2])

    # If sys.stdin is passed to API functions as read file, input_content_iterator just yields
    #  the input as TEIFile class can take TextIOWrapper as main_input.
    if input_path == '-':
        if stdin_format == 'stdin_xml':
            yield sys.stdin.buffer.read(), group_name, None, None  # Group name is None
        elif stdin_format == 'stdin_txt':
            yield from _txt_yield(sys.stdin, group_name, group_name_is_dir, group_title, use_zip_name,
                                  include_the_path=include_the_path)
        else:
            raise ValueError(f'Format of STDIN not provided! Options are [stdin-txt, stdin-xml]')

    else:
        if stdin_format is not None:
            raise ValueError(f'Both input path and stdin format {stdin_format} were provided!'
                             f' Not reading from STDIN!')
        yield from _input_iterator_rec(Path(input_path), group_name, group_name_is_dir, group_title, use_zip_name,
                                       include_the_path)


def detect_output_type(output_file_or_dir):
    """
    Determines the type of output based on the provided file or directory path.
    It identifies whether the output should be written to standard output (STDOUT),
    an XML file, a ZIP archive, or a directory, and handles directory creation if needed.

    :param: output_file_or_dir : Path or str
        The file path or directory where the output should be written. If '-' is provided,
        the output type is set to STDOUT.
    """

    if str(output_file_or_dir) == '-':
        output_type = 'STDOUT'
    elif output_file_or_dir.suffix.lower() == '.xml':
        output_type = 'XML'
    elif output_file_or_dir.suffix.lower() == '.zip':
        output_type = 'ZIP'
    else:
        output_type = 'DIR'
        if not output_file_or_dir.is_dir():  # Try to create the output dir
            try:
                output_file_or_dir.mkdir(parents=True)
            except (FileExistsError, PermissionError) as e:
                e.add_note(f'Could not create directory {output_file_or_dir} to write output files!')
                raise

    return output_type


class OpenFileOrSTDStreams:
    """Unified opener for files and STD streams (STDIN, STDOUT)"""
    _MODE_FOR_STD_STREAMS = {'r': sys.stdin,
                             'rb': sys.stdin.buffer,
                             'w': sys.stdout,
                             'wb': sys.stdout.buffer
                             }

    def __init__(self, path, mode, **kwargs):
        if path == '-':
            fh = self._MODE_FOR_STD_STREAMS.get(mode)
            if fh is None:
                raise ValueError(f'Mode ({mode}) is invalid for STD stream (-)!'
                           f' Options are {list(self._MODE_FOR_STD_STREAMS.keys())} !')
        else:
            fh = None

        self._fh = fh
        self._path = Path(path)
        self._mode = mode
        self._kwargs = kwargs

    def __enter__(self):
        if self._fh is None:
            self._fh = open(self._path, self._mode, **self._kwargs)
        return self._fh

    def __exit__(self, exc_type, exc_value, exc_traceback):
        if self._fh is not None:
            self._fh.close()
