import sys
from functools import partial
from multiprocessing import Pool
from itertools import chain

from .helpers.spacy_helper import init_spacy, sketch_paragraph_annotator_spacy, spl_process_paragraph_spacy, \
    spacy_tag_generator
from .helpers.emtsv_helper import sketch_paragraph_annotator_emtsv, \
    spl_process_paragraph_emtsv, emtsv_tag_generator_factory

# Generic API for creating Sketch Engine vertical XML and SPL formats with emtsv and SpaCy

DEFAULT_NLP_LIB = {'nlp_lib': 'spacy', 'spacy_model': 'en_core_web_sm'}


# ######################################################## SKETCH ######################################################
def _process_paragraphs_single(paragraphs_list, paragraph_annotator_func, _):
    """
    Single thread processing of TEI XML body. Yields the content of Sketch Engine vertical XML one line at a time.

    :param: paragraphs_list: List of strings containing paragraphs.
    :param: paragraph_annotator_func: _sketch_paragraph_annotator_spacy or _sketch_paragraph_annotator_emtsv function.
    """
    yield from chain.from_iterable(map(paragraph_annotator_func, paragraphs_list))


def _process_paragraphs_parallel(paragraphs_list, paragraph_annotator_func, no_of_processes):
    """
    Multi thread processing of TEI XML body. Yields the content of Sketch Engine vertical XML one line at a time.

    :param: paragraphs_list: List of strings containing paragraphs.
    :param: paragraph_annotator_func: _sketch_paragraph_annotator_spacy or _sketch_paragraph_annotator_emtsv function.
    :param: no_of_processes: Number of processes to run multiprocessing.Pool with.
    """
    with Pool(no_of_processes) as p:
        yield from chain.from_iterable(p.map(paragraph_annotator_func, paragraphs_list, chunksize=10000))


def vertical_lines_generator(metadata_dict, meta_fields_to_annotate, paragraphs_list, paragraph_annotator_func,
                             no_of_processes, filename=None):
    """
    Main processing function for Sketch Engine vertical XML creation:
     https://www.sketchengine.eu/documentation/preparing-corpus-text/
    Metadata are extracted from BS4 object using the supplied configuration,
     while paragraphs_list contains the text to annotate either with a Spacy or emtsv NLP API.
    The result is in Sketch Engine vertical XML format.

    :param: metadata_dict: The key-value pairs of metadata.
    :param: paragraphs_list: List of strings containing paragraphs to annotate (extracted from TEI XML body).
    :param: paragraph_annotator_func: _sketch_paragraph_annotator_spacy or _sketch_paragraph_annotator_emtsv function.
    :param: no_of_processes: if more than one, paragraphs will be processed in parallel.
    """
    # Can return empty iterator if no content found
    if len(paragraphs_list) > 0:
        print(filename)

        # 1. Select sequential or parallel processing of paragraphs
        if not isinstance(no_of_processes, int) or no_of_processes < 1:
            raise ValueError(f'Parameter <no_of_processes> can either be 1 or higher integer, not {no_of_processes} !')
        elif no_of_processes == 1:
            paragraph_process_func = _process_paragraphs_single
        else:
            paragraph_process_func = _process_paragraphs_parallel

        # 2. Format metadata and create <doc> line
        meta_pairs_str = " ".join(f'{meta_pair[0]}="{meta_pair[1]}"' for meta_pair in metadata_dict)
        yield f'<doc {meta_pairs_str}>'

        # 3. Annotate title of the TEI XML document separately in <head> tag
        for meta_val in meta_fields_to_annotate:
            yield '<head>'
            yield from paragraph_annotator_func(meta_val, filename=filename)
            yield '</head>'

        # 4. Generate lines of Sketch Engine vertical XML (sequentially or parallel)
        yield from paragraph_process_func(paragraphs_list, paragraph_annotator_func, no_of_processes)

        # 5. Close Sketch Engine vertical XML document with end doc tag
        yield '</doc>'


# ######################################################## SPL #########################################################


def spl_document(paragraphs_list, paragraph_to_spl_fun):
    """
    Iterator yielding paragraphs by sentence to get sentence per line (SPL) format.

    :param: paragraphs_list: The list of paragraphs to annotate
    :param: paragraph_to_spl_fun: _spl_process_paragraph_emtsv or _spl_process_paragraph_spacy
    """
    # Can return empty iterator if no content found
    if len(paragraphs_list) > 0:
        for paragraph in paragraphs_list[:-1]:
            yield from paragraph_to_spl_fun(paragraph)
            yield ''  # Empty line after each paragraph of the document except the last one.
        yield from paragraph_to_spl_fun(paragraphs_list[-1])


# ############################################# NLP FUNCTION SELECTION #################################################
def nlp_lib_factory(func, **kwargs):
    if all(kwarg is not None for kwarg in kwargs):
        return partial(func, **kwargs)
    else:
        return None
    

def setup_annotator_fun(output_mode, nlp_args: dict = None):
    """
    Lookup table for normalising NLP function used in vertical and SPL modes.
    :param: output_mode: 'vertical' or 'spl'
    :param: :nlp_args: Dict or None
        - 'nlp_lib': 'emtsv' or 'spacy'
        - 'spacy_model': 'en_core_web_sm' or any spacy model
        - 'emtsv_server': EMTSV server address
        - 'msd': 'xpos' or 'ud'
    """
    # TODO itt legyenek a default változók  --> jó így?
    # TODO az egységes nlp funkció a transform-hoz!  --> jó így?
    if nlp_args is None or len(nlp_args) == 0:
        nlp_args = {}
        nlp_args.update(DEFAULT_NLP_LIB)  # Default is Spacy with en_core_web_sm
        print('No nlp_args provided, using default: Spacy en_core_web_sm!', file=sys.stderr)

    nlp_lib = nlp_args.get('nlp_lib')
    if nlp_lib == 'emtsv' and nlp_args.get('emtsv_server') is None:
        raise ValueError('For using emtsv the emtsv_server address must be specified!')
    elif nlp_lib == 'spacy' and nlp_args.get('spacy_model') is None:
        nlp_args.update(DEFAULT_NLP_LIB)  # Default is Spacy with en_core_web_sm

    func_lookup_table = {'vertical': {'emtsv': partial(sketch_paragraph_annotator_emtsv,
                                                       emtsv_server=nlp_args.get('emtsv_server'),
                                                       tokenize_locally=nlp_args.get('tokenize_locally')),
                                      'spacy': partial(sketch_paragraph_annotator_spacy,
                                                       nlp=init_spacy(nlp_args.get('spacy_model'), spl=False))},
                         'spl': {'emtsv': partial(spl_process_paragraph_emtsv,
                                                  emtsv_server=nlp_args.get('emtsv_server')),
                                 'spacy': partial(spl_process_paragraph_spacy,
                                                  nlp=init_spacy(nlp_args.get('spacy_model')))},
                         'tokenize': {'emtsv': emtsv_tag_generator_factory(emtsv_server=nlp_args.get('emtsv_server'),
                                                                           with_sent_tags=nlp_args.get('with_sent_tags')
                                                                           ),
                                      'spacy': partial(spacy_tag_generator,
                                                       nlp=init_spacy(nlp_args.get('spacy_model')),
                                                       with_sent_tags=nlp_args.get('with_sent_tags'))
                                      }
                         }

    selected_output_mode = func_lookup_table.get(output_mode)
    if selected_output_mode is None:
        raise ValueError(f'Output mode ({output_mode}) is invalid! Options are {list(func_lookup_table.keys())} !')

    selected_nlp_lib = selected_output_mode.get(nlp_lib)
    if selected_nlp_lib is None:
        raise ValueError(f'The selected NLP library ({nlp_lib}) for output mode ({output_mode}) is invalid!'
                         f' Options are {list(func_lookup_table[selected_output_mode].keys())} !')

    return selected_nlp_lib
