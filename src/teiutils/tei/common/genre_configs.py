# TEI XML tags that are excluded by default for some processing scenarios, including text extraction.
BASE_EXCLUDED_TAGS = (('note', {}), ('div', {'type': 'comments_container'}),  # Notes/Comments
                      # Headings/Titles/Subtitles
                      ('head', {}), ('head', {'type': 'title'}), ('head', {'type': 'subtitle'}))
