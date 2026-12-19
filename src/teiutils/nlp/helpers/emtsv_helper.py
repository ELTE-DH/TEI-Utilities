import sys
import time
from functools import partial
from itertools import islice, tee

from quntoken import tokenize
from requests import post as requests_post, RequestException


class EMTSVRequestException(Exception):
    """A special exception to signal that the request has failed"""
    pass


def execute_emtsv_request(input_iterator, modules, server_name, retry=5):
    """
    Execute a request to an emtsv REST API from a file-like object input (raw text, or emtsv formatted text)
    :param input_iterator: a file-like object input (raw text, or emtsv formatted text)
    :param modules: The name of the modules to use
    :param server_name: The group_name of the emtsv server
    :param retry: The number of retries
    :return: The iterator of the raw text output of emtsv by lines (line endings stripped)
    """

    if server_name is None:
        raise ValueError('No EMTSV SERVER (emtsv_server) API endpoint address provided!')

    if len(modules) == 0:
        raise ValueError(f'emtsv modules (modules) cannot be empty!')

    for i in range(1, retry + 1):
        try:
            r = requests_post(f'{server_name}/{"/".join(modules)}', files={'file': input_iterator},
                              data={'conll_comments': True}, stream=True)
            if r.status_code != 200:
                # If 400 is returned, something is wrong with the input -> lib error
                # If 500 is returned, something is wrong with emtsv itself
                raise EMTSVRequestException(f'emtsv error happened (try{i}):'
                                            f' {r.status_code} {r.reason} input: {input_iterator}')
            else:
                return r.iter_lines(decode_unicode=True)
        except RequestException as e:
            print('Network error happened (retry', i, '):', e, file=sys.stderr)
            time.sleep(1)  # TODO do we need to pause?
    else:
        raise EMTSVRequestException(f'Could not process input: {input_iterator}')


def emtsv_sentence_gen(paragraph, modules, server_name):
    """
    Generator that returns emtsv format data by sentences.
    """
    # 1. Send request
    emtsv_return_generator = execute_emtsv_request(paragraph, modules=modules, server_name=server_name)
    # 2. Strip header
    next(emtsv_return_generator)
    # 3. Gather and yield sentences
    sentence = []
    for emtsv_token_line in emtsv_return_generator:
        emtsv_token_line = emtsv_token_line.strip()

        if len(emtsv_token_line) == 0:  # sentences are separated by empty line
            yield sentence
            sentence = []
        else:
            sentence.append(emtsv_token_line.split('\t'))

    if len(sentence) > 0:
        yield sentence


def emtsv_format_sentence(token_list, sent, token_format, glue_token, col_len, filename=None):
    # 1. Write tokens except the last one (because glue token handling)
    for columns in sent[:-1]:
        ret_token, glue = _emtsv_format_token(columns, token_format, col_len, filename=filename)
        token_list.append(ret_token)
        if glue:
            token_list.append(glue_token)
    # 2. Write the last token of the sentence
    ret_token, _ = _emtsv_format_token(sent[-1], token_format, col_len, filename=filename)
    token_list.append(ret_token)


def _emtsv_format_token(columns_splited, format_str, col_len, filename=None):
    if len(columns_splited) != col_len:
        raise ValueError(f'Exactly {col_len} columns separated with TABs expected instead of {len(columns_splited)} '
                         f'columns in {filename} from output {columns_splited} !')
    form, wsafter, *rest = columns_splited  # anas, lemma, xpostag columns are collected in rest if they exists
    # rest is empty list/slice if there is only two columns. No exception if only one value has to be substituted!
    return format_str.format(form, *rest[1:]), len(wsafter) == 2


def get_emtsv_token_list(text, modules, server_name):

    # TODO milestone tag
    # Send request
    emtsv_return_generator = execute_emtsv_request(text, modules=modules, server_name=server_name)
    list_tsv = ['<s>']
    next(emtsv_return_generator, None)  # Remove header
    for e in emtsv_return_generator:
        e = e.strip()
        if len(e) > 0:  # If not sentence end, append output
            e = e.split('\t')
            list_tsv.append(e)
        else:  # If sentence end, append end-sentence and begin-sentence tag
            list_tsv[-1][1] = '""'  # After the last token in the sentence there cannot be whitespace!
            list_tsv.append('</s>')
            list_tsv.append('<s>')
    # Remove last '<s>'
    list_tsv = list_tsv[:-1]

    return list_tsv


def sketch_paragraph_annotator_emtsv(paragraph, emtsv_server, filename=None, tokenize_locally=False):
    """
    Tokenize input paragraph using emtsv_server (EMTSV) and return list of Sketch Engine vertical XML lines.

    :param: paragraph: Raw text input paragraph
    :param: emtsv_server: address of running EMTSV server
    :param: filename: If provided, it is used in error message.
    :param: tokenize_locally: If True, will use quntoken package locally to tokenize paragraph text.
    """
    # Special characters break emtsv pipe
    paragraph = paragraph.replace('\N{LINE SEPARATOR}', ' ')  # [LSEP] = \u2028
    paragraph = paragraph.replace('\N{Next Line}', '\n')  # [LEN]
    paragraph = paragraph.replace('\t', ' ')
    paragraph = paragraph.replace('\N{PARAGRAPH SEPARATOR}', '\n')
    paragraph = paragraph.replace('\ufff3', '')  # Unknown character

    paragraph_in_lines_of_annotation = []
    # TODO legyen emtsv-o feldolgozó opció
    #   paragrafus letokenizálódik quntokennel --> belerakjuk a # paragraph határ commenteket --> az egészet egyben
    #   elküldeni  --> így jó?

    if tokenize_locally:
        tokens_iterator = tokenize(paragraph)  # Tokenize with quntoken. Local tokenization is much faster.
        paragraph = f"form\twsafter\n{''.join(tokens_iterator)}".encode('utf-8')  # Add colnames to head
        modules = ('morph', 'pos')
    else:
        modules = ('tok', 'morph', 'pos')

    # Parse response to sentences
    for sent in emtsv_sentence_gen(paragraph, modules, emtsv_server):
        paragraph_in_lines_of_annotation.append('<s>')
        emtsv_format_sentence(paragraph_in_lines_of_annotation, sent, '{0}\t{1}\t{2}', '<g/>', 5, filename=filename)
        paragraph_in_lines_of_annotation.append('</s>')

    return paragraph_in_lines_of_annotation


def spl_process_paragraph_emtsv(paragraph, emtsv_server, filename=None):
    """
    Split paragraph into sentences using emtsv. Yields sentence.
    """
    for sent in emtsv_sentence_gen(paragraph, ('tok',), emtsv_server):
        tokens_line = []
        emtsv_format_sentence(tokens_line, sent, '{0}', '<g/>', 2, filename=filename)
        yield ''.join(_detokenize(tokens_line))


def _detokenize(tokens_line):
    for a, b in _n_gram_gen(tokens_line[:-1], 2):
        if a != '<g/>':  # Do not print glues and space after them
            yield a
            if b != '<g/>':  # Do not put space before glues
                yield ' '
    yield tokens_line[-1]  # The last item should not be glue and tokens_line should not be empty!


def _n_gram_gen(inp_it, n):
    """N-gram generator helper function"""
    return zip(*(islice(it, i, None) for i, it in enumerate(tee(inp_it, n))))


def emtsv_tag_generator_factory(emtsv_server, with_sent_tags):
    emtsv_modules = ('tok', 'morph', 'pos', 'conv-morph')
    if with_sent_tags:
        emtsv_func = get_emtsv_token_list
    else:
        emtsv_func = emtsv_sentence_gen
    return partial(emtsv_func, modules=emtsv_modules, server_name=emtsv_server)
