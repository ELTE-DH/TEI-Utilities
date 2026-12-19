from bs4 import BeautifulSoup


def _remove_consecutive_spaces(text):
    """Replace all multiple consecutive whitespace instances in each paragraph with single whitespace"""
    while '\N{SPACE}\N{SPACE}' in text:  # While double space in paragraph
        text = text.replace('\N{SPACE}\N{SPACE}', '\N{SPACE}')  # Double space to single space
    return text


def escape_html_and_normalise_whitespaces(text):
    """
    Helper function for escaping metadata for Sketch Engine vertical format (which contains XML tags).
        * Whitespaces should be SPACE (newline, TAB -> SPACE)
        * Double quotation marks ("), ampersand (&) and comparison (<, >) symbols have syntactic meaning in XML,
         and must be escaped to the appropriate entities.
    """
    new_a_text = text.replace('\n', '\N{SPACE}') \
                     .replace('\t', '\N{SPACE}') \
                     .replace('&', '&amp;') \
                     .replace('"', '&quot;') \
                     .replace('<', '&lt;') \
                     .replace('>', '&gt;')

    new_a_text = _remove_consecutive_spaces(new_a_text)

    return new_a_text


def get_body_text(tei_content: (str, bytes), excluded_tags: tuple, pretty: bool = False, as_list: bool = False):
    """
    Generic function for extracting text from <body>. Works with all genre level 1 versions.
    Excluded tags are deleted from the body of the text, as their text does not contribute to the text of the article.

    :param: tei_content: TEI XML content as bytes or string.
    :param: excluded_tags: Tuple of tag name and attribute dictionary tuples that are to be removed from the body of the
        TEI XML before extracting body content.
    :return: List of paragraphs from TEI XML.
    """

    # Create separate BeautifulSoup4 object to make sure TEIFile soup is not altered by removing excluded tags
    soup = BeautifulSoup(tei_content, 'lxml-xml')
    # Take body of TEI XML to extract text from
    body = soup.find('body')
    assert body is not None

    # Remove excluded tags from BeautifulSoup object
    for excluded_tag in excluded_tags:
        for tag in body.find_all(*excluded_tag):
            tag.decompose()

    paragraph_list = []
    for main_subtree in body.find_all(recursive=False):
        paragraph = main_subtree.text.strip().replace('\n', '\N{SPACE}')

        if len(paragraph) > 0:
            paragraph = _remove_consecutive_spaces(paragraph)
            paragraph_list.append(paragraph)

    if not as_list:
        if pretty:
            joiner = '\N{NEW LINE}\N{NEW LINE}'
        else:
            joiner = '\N{SPACE}'
        return joiner.join(paragraph_list)
    else:
        return paragraph_list


# TODO further level text functions to be developed
