import datetime
import m2r2

project = "Tempesta FW"
copyright = " %s, Tempesta Technologies Inc." % datetime.date.today().year

extensions = [
    'myst_parser',
]
source_suffix = ['.md', '.rst']
root_doc = 'index'

m2r_parse_relative_links = True

html_theme_options = {
    "collapse_navigation": False,
    "style_nav_header_background": "#08604d",
    "style_external_links": True,
    'vcs_pageview_mode': 'edit',
    "navigation_depth": 3,
    'topbar_links': {
        'Tempesta FW': 'https://tempesta-tech.com',
        'Services': 'https://tempesta-tech.com/development-services',
        'Blog': 'https://tempesta-tech.com/blog/',
        'Tempesta Technologies': 'https://tempesta-tech.com/company',
    },
}

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
#html_static_path = ['_static']


# Workaround for m2r2 bug, which still happens on rtfd.
# https://github.com/sphinx-doc/sphinx/issues/8395#issuecomment-725355567
current_m2r2_setup = m2r2.setup
def patched_m2r2_setup(app):
    try:
        return current_m2r2_setup(app)
    except (AttributeError):
        app.add_source_suffix(".md", "markdown")
        app.add_source_parser(m2r2.M2RParser)
    return dict(
        version=m2r2.__version__, parallel_read_safe=True, parallel_write_safe=True,
    )
m2r2.setup = patched_m2r2_setup
