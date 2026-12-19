from pathlib import Path
from functools import cache
from jinja2 import Environment, FileSystemLoader


@cache
def _jinja_template_factory(template_w_path: Path):
    """ Create a pre-initialised render() function
        INFO: https://jinja.palletsprojects.com/en/3.1.x/api/
    """
    templates_dir = template_w_path.parent
    template_name = template_w_path.name
    env = Environment(loader=FileSystemLoader(templates_dir), autoescape=True)
    template = env.get_template(template_name)

    return template.render  # E.g. template.render(**variables_dict)


def render_jinja_template(teifile, template):
    """
    Render a Jinja template with TEIFile object passed as variable. Allows for different metadata to be extracted in
    the Jinja template.
    :param: teifile: TEIFile object.
    :param: template: Jinja tempalte. If None, default teifile.jinja_template is used.
    """
    if template is None:
        template = teifile.jinja_template

    render_fun = _jinja_template_factory(template)  # Cached

    return render_fun(teifile=teifile)
