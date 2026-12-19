import spacy


def init_spacy(spacy_model, spl=True):
    """
    Load SpaCy model and enable senter pipe to increase sentence parsing efficiency.
    """
    if spacy_model is not None:
        nlp = spacy.load(spacy_model)
        if spl:
            # For exclusively sentence generation this is the suggested method for faster and more accurate processing.
            # https://spacy.io/models  --> 'Use senter rather than parser for fast sentence segmentation'
            nlp.disable_pipe('parser')
            nlp.enable_pipe('senter')
        return nlp


def sketch_paragraph_annotator_spacy(paragraph, nlp, filename=None):
    """
    Tokenize input paragraph using NLP (SpaCy model) and return list of Sketch Engine vertical XML lines.

    :param: paragraph: A string containing a paragraph extracted from TEI XML body.
    :param: nlp: An initialized instance of a SpaCy model.
    """
    _ = filename

    paragraph_in_lines_of_annotation = []
    # 1. Process paragraph
    paragraph_nlp = nlp(paragraph)
    # 2. Write sentences
    for sentence in paragraph_nlp.sents:
        paragraph_in_lines_of_annotation.append('<s>')
        # 3. Write tokens except the last one (because glue token handling)
        for token in sentence[:-1]:
            paragraph_in_lines_of_annotation.append(f'{token.text}\t{token.lemma_}\t{token.pos_}')
            if not token.whitespace_:
                paragraph_in_lines_of_annotation.append('<g/>')
        # 4. Write the last token of the sentence
        paragraph_in_lines_of_annotation.append(f'{sentence[-1].text}\t{sentence[-1].lemma_}\t{sentence[-1].pos_}')
        paragraph_in_lines_of_annotation.append('</s>')
    return paragraph_in_lines_of_annotation


def spl_process_paragraph_spacy(paragraph, nlp, filename=None):
    """
    Split paragraph into sentences using SpaCy. Yields sentence text.
    """
    _ = filename

    p = nlp(paragraph)
    for sent in p.sents:
        yield sent.text


def spacy_tag_generator(text, nlp, with_sent_tags=True):
    """
    Function to transform SPACY output into EMTSV format for unified usage option.
    """
    # TODO milestone tag

    spacy_res = nlp(text)

    token_list = []
    prev = None

    for sent in spacy_res.sents:
        sent_tokens = []
        if with_sent_tags:
            sent_tokens.append('<s>')

        for t in sent:
            current = t.text
            if current == 'e' and prev == '-' and len(t.whitespace_) > 0:  # -e
                sent_tokens[-1][0] += current
                sent_tokens[-1][1] = f'"{t.whitespace_}"'
                sent_tokens[-1][5] = t.pos_
                prev = current
                continue
            form = t.text
            # TODO The following need to be decided
            anas = '{}'
            lemma = t.lemma_
            xpostag = t.dep_
            upostag = t.pos_
            wsafter = f'"{t.whitespace_}"'
            feats = str(t.morph)
            sent_tokens.append([form, wsafter, anas, lemma, xpostag, upostag, feats])
            prev = current
        if sent_tokens[-1][5] == 'PUNCT' and sent_tokens[-1][1] == '" "':
            # Last punct in sentence shouldn't have whitespace after
            sent_tokens[-1][1] = '""'

        if with_sent_tags:
            sent_tokens.append('</s>')
            token_list.extend(sent_tokens)
        else:
            token_list.append(sent_tokens)

    return token_list
