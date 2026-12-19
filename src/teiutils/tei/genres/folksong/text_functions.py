from bs4 import BeautifulSoup


# ################################################## TEXT EXTRACTION ###################################################
def get_text_from_folksong_level1(tei_content: (str, bytes), excluded_tags: tuple, pretty: bool = False,
                                  as_list: bool = False):
    """
    Read TEI-XML file, and return the contents of the l (line) tags as string.
    :param tei_content:
    :param excluded_tags:
    :return: The poem as a string.
    """
    # Create separate BeautifulSoup4 object to make sure TEIFile soup is not altered by removing excluded tags
    soup = BeautifulSoup(tei_content, 'lxml-xml')
    # Take body of TEI XML run exclude tags from
    body = soup.find('body')
    # Remove excluded tags from BeautifulSoup object
    for excluded_tag in excluded_tags:
        for tag in body.find_all(*excluded_tag):
            tag.decompose()

    root = soup.find('text').find('body').find('div')
    verses = root.find_all('lg')

    if pretty:
        line_joiner = '\N{NEW LINE}'
        verse_joiner = '\N{NEW LINE}\N{NEW LINE}'
    else:
        line_joiner = '\N{SPACE}'
        verse_joiner = '\N{SPACE}'

    text = [line_joiner.join([_text_cleaner(line.get_text(strip=True)) for line in verse.find_all('l')])
            for verse in verses]

    if not as_list:
        text = verse_joiner.join(text) + '\N{SPACE}'  # TODO ez a space miért kell? Valami a GLUE tokenekkel.

    return text


def _text_cleaner(text: str) -> str:
    text = text.replace('\N{Soft Hyphen}', '')  # Soft-hyphens have to be removed
    # Non-normal quotation marks are mis-handled by emtsv
    text = text.replace('\N{RIGHT DOUBLE QUOTATION MARK}', '\N{QUOTATION MARK}')
    text = text.replace('\N{LEFT DOUBLE QUOTATION MARK}', '\N{QUOTATION MARK}')
    text = text.replace('\N{DOUBLE LOW-9 QUOTATION MARK}', '\N{QUOTATION MARK}')
    text = text.replace('\N{RIGHT SINGLE QUOTATION MARK}', '\N{APOSTROPHE}')

    return text