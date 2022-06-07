import datetime
import m2r2 as m2r

project = "Tempesta FW"
copyright = " %s, Tempesta Technologies Inc." % datetime.date.today().year

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "myst_parser",
]
exclude_patterns = ["venv"]
source_suffix = [".md", ".rst"]
root_doc = "index"
templates_path = ["./_templates/"]

html_theme = "sphinx_ansible_theme"
html_logo = "tempesta_technologies_logo_small_colored.png"
html_favicon = "favicon.ico"
html_static_path = ['_static']
html_css_files = [
    'css/custom.css',
]

html_theme_options = {
    "collapse_navigation": False,
    "style_nav_header_background": "#08604d",
    "vcs_pageview_mode": "blob",
    "navigation_depth": 4,
    "display_version": False,
    "topbar_links": {
        "Tempesta FW": "https://tempesta-tech.com",
        "Services": "https://tempesta-tech.com/development-services",
        "Blog": "https://tempesta-tech.com/blog/",
        "Tempesta Technologies": "https://tempesta-tech.com/company",
    },
}

html_context = {
    #    "display_github": False, # Add 'Edit on Github' link instead of 'View page source'
    "last_updated": True,
    "commit": False,
}

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
# html_static_path = ['_static']


def setup(app):
    app.add_config_value("no_underscore_emphasis", False, "env")
    app.add_config_value("m2r_parse_relative_links", True, "env")
    app.add_config_value("m2r_anonymous_references", False, "env")
    app.add_config_value("m2r_disable_inline_math", False, "env")
    app.add_config_value("m2r_use_mermaid", False, "env")
    app.add_directive("mdinclude", m2r.MdInclude)
