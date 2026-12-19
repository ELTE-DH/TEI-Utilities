import json
from datetime import date
from collections import Counter

from bs4 import BeautifulSoup

from teiutils.nlp.nlp_functions import setup_annotator_fun
from teiutils.tei.genres.poem.text_functions import get_text_from_poetry_level1


# ############################################# MAIN LEVEL CHANGE FUNCTIONS ############################################
def generate_poem_level2_from_level1(tei_str, nlp_args):

    nlp_args['with_sent_tags'] = True  # Both EMTSV and Spacy annotation requires <s> tags

    msd = nlp_args.get('msd')

    soup = copy_and_clean_soup(tei_str)

    # Rip text from XML and get EMTSV result for each token in text as list of lists
    nlp_res_as_list_func = setup_annotator_fun('tokenize', nlp_args)
    nlp_res_as_list = nlp_res_as_list_func(get_text_from_poetry_level1(str(soup), excluded_tags=()))

    # Each line is line's words without whitespaces.
    line_tokens = get_lines_tokens_from_teixml(soup)

    # Organise EMTSV words into lines accoring to <l> tag contents
    list_poem_structure = emtsv_output_by_l_tag_content(nlp_res_as_list, line_tokens)

    # Generate <l> tags with level 2 TEI <w> and <pc> tags
    pc_and_w_counts = Counter()
    l_tags = [make_ltag_contents_from_wtags(list_line, msd, soup, pc_and_w_counts)
              for list_line in list_poem_structure]

    # Create new soup - copy original soup and replace <body> with new <l> tags
    insert_ltags_into_soup(soup, l_tags)

    # Add <change> log tag
    add_change_tag(soup, 'level2')

    return soup


# ################################################# LEVEL 1 --> LEVEL 2 ################################################
def copy_and_clean_soup(tei_str):

    # Remove TEI namespace from input content in order to preserve tag names
    tei_namespace_attribute = 'xmlns:tei="http://www.tei-c.org/ns/1.0"'
    replace_namespace = tei_namespace_attribute in tei_str
    # Noop if the previous is False
    tei_str = tei_str.replace('xmlns:tei="http://www.tei-c.org/ns/1.0"', '')
    # Create separate BeautifulSoup4 object to make sure TEIFile soup is not altered by removing excluded tags
    soup = BeautifulSoup(tei_str, 'lxml-xml')
    # Add namespace again for TEI
    if replace_namespace:
        soup.find('TEI')['xmlns:tei'] = 'http://www.tei-c.org/ns/1.0'
    for l_tag in soup.body.find_all('l'):
        l_text = l_tag.get_text(strip=True)
        l_text = l_text.replace('\N{Soft Hyphen}', '')  # Soft-hyphens have to be removed
        # Non-normal quotation marks are mis-handled by emtsv
        l_text = l_text.replace('\N{RIGHT DOUBLE QUOTATION MARK}', '\N{QUOTATION MARK}')
        l_text = l_text.replace('\N{LEFT DOUBLE QUOTATION MARK}', '\N{QUOTATION MARK}')
        l_text = l_text.replace('\N{DOUBLE LOW-9 QUOTATION MARK}', '\N{QUOTATION MARK}')
        l_text = l_text.replace('\N{RIGHT SINGLE QUOTATION MARK}', '\N{APOSTROPHE}')
        l_tag.string = l_text

    return soup


def get_lines_tokens_from_teixml(soup):
    """
    Reads TEI-XML file containing a poem and places <l> tag (line) strings into list as elements without soft-hyphens
    or whitespaces.
    :param soup: TEI XML BeautifulSoup instance
    :return: list that contains the poem lines without whitespaces
    """
    list_lines = []
    for l_tag in soup.body.find_all('l'):
        l_text = l_tag.get_text(strip=True)
        list_lines.append(l_text.split())

    return list_lines


def group_tokens_to_words(input_iterator):
    words = []
    tokens = []
    wsbefore = True  # First token cannot be join="left"!
    for tok in input_iterator:

        if isinstance(tok, str):
            # Stentence ended with '</s>' followed by '<s>' -> yield
            if len(tokens) > 0:
                if isinstance(tokens[-1], str):
                    yield ''.join(words), tokens
                    words = []
                    tokens = []
                elif tokens[-1][-1] == 'right':
                    tokens[-1][-1] = None  # Last token should not join right!
            tokens.append(tok)
            wsbefore = True
        else:
            form, wsafter, *_ = tok
            upos = tok[5]
            wsafter = len(wsafter) != 2
            join_val = None  # e.g. En dash ("–", "gondolatjel")
            if upos == 'PUNCT':
                if not wsbefore:  # If both wsbefore and after is False join left
                    join_val = 'left'
                elif not wsafter:
                    join_val = 'right'
            elif form == '-e':
                tokens[-1][-1] = None
                join_val = 'left'

            tok.append(join_val)

            words.append(form)
            tokens.append(tok)
            # Anything that has space after it can be yielded else collect
            if wsafter:
                yield ''.join(words), tokens
                words = []
                tokens = []

            wsbefore = wsafter

    # Last </s> must be yielded!
    if len(tokens) > 0:
        yield ''.join(words), tokens


def emtsv_output_by_l_tag_content(emtsv_tokens, ltag_words):
    """
    Transforms a two-dimensional list containing the emtsv annotation of a poem into a three-dimensional list
    where the annotations for each line are is placed in a separate list.
    :param emtsv_tokens: TSV format annotations for a poem generated by e-magyar (emtsv) and as a list
    :param ltag_words: Two-dimensional list, which contains one poem's emtsv generated annotations.
    :return: A three-dimensional list containing the emtsv annotations of a poem with each line in a separate list.
    """
    # Generator for word to token(s) mapping of the tokenised text
    g = group_tokens_to_words(emtsv_tokens)
    lines_tokens = []
    for line_words in ltag_words:  # [['Góg', 'és', 'Magóg', ...]]
        line_tokens = []
        for line_word in line_words:
            word, tokens = next(g, (None, None))
            if word == line_word:
                line_tokens.extend(tokens)
            else:
                raise ValueError(f'Token and word grouping inconsistent! {line_word} != {word}')

        lines_tokens.append(line_tokens)

    return lines_tokens


def make_ltag_contents_from_wtags(list_line, msd: str, soup, pc_and_w_counts):
    """
    From a list containing the tokens of a line of a poem as lists,
     create a TEI-XML <l> tag containing the members <w> and <pc> of the tokens of the line
     that carry the grammatical properties of the tokens.
    :param list_line: list, which contains one poem's emtsv generated annotations.
    :param msd: string. "ud" OR "xpos".
     - "ud": the "msd" attribute of <w> tags will contain the Universal Dependencies format annotation.
     - "xpos": the "msd" attribute of <w> tags will contain the emMorph-type annotation.
    :parapm pc_and_w_counts: Counter for the pc and wc tag IDs
    :param soup: BeaautifulSoup object
    :return: TEI-XML <l> tag.
    """
    l_tag_contents = []
    for line in list_line:
        if isinstance(line, str):
            pass  # TODO ez a milestone tag
        else:
            form, _, morph, lemma, xpos, upos, feats, join_val = line

            attribs = {'pos': upos}

            if upos == 'PUNCT':
                # Set attributes for pc tag
                tag_name = 'pc'
            else:
                # Set attributes for w tag
                # Decide msd
                if msd == 'xpos':
                    attribs['msd'] = xpos
                else:
                    attribs['msd'] = feats

                attribs['lemma'] = lemma
                attribs['type'] = get_morphemes(morph, xpos)

                tag_name = 'w'

            if join_val is not None:
                attribs['join'] = join_val

            tag = soup.new_tag(tag_name, **attribs)

            pc_and_w_counts[tag_name] += 1
            tag_count = pc_and_w_counts[tag_name]
            tag['xml:id'] = f'{tag_name}{tag_count}'

            tag.string = form
            l_tag_contents.append(tag)

    return l_tag_contents


def get_morphemes(morph, xpos) -> str:
    """
    Based on a list of emtsv annotations, it returns the structure of the word split into morphemes.
    :param morph: morpheme emtsv string
    :param xpos: xpos emtsv string
    :return: Morpheme structure of word
    """
    morph = json.loads(morph)

    morph_structure = 'no'
    for msd_var in morph:
        if msd_var['tag'] == xpos:
            morph_structure = msd_var['morphana']
            break

    return morph_structure


def insert_ltags_into_soup(soup, l_tags):
    """
    Creates skeleton TEI-XML file based on input TEI-XML and fills content with l_tags.
    :param soup:
    :param l_tags: List of <l> tags to be inserted into TEI-XML
    :return: Filled TEI-XML
    """

    soup_l_tags = soup.body.find_all('l')
    for l_num, (l_tag_list, line) in enumerate(zip(l_tags, soup_l_tags, strict=True), start=1):
        line.clear()
        line.extend(l_tag_list)
        line['xml:id'] = f'l{l_num}'

    for lg_num, lg_tag in enumerate(soup.body.find_all('lg'), start=1):
        lg_tag['xml:id'] = f'lg{lg_num}'


def add_change_tag(soup, change_text):
    """
    Insert change log into TEI-XML header.
    :param soup: TEI XML BeautifulSoup object
    :param change_text:
    """
    change_tag = soup.new_tag('change', when=date.today().isoformat())
    change_tag.string = change_text
    for revisionDesc in soup.find_all('revisionDesc'):
        revisionDesc.append(change_tag)
