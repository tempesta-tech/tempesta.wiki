import datetime
import m2r2

project = "Tempesta FW"
copyright = " %s, Tempesta Technologies Inc." % datetime.date.today().year

extensions = [
    'myst_parser',
    'm2r'
]
source_suffix = ['.md', '.rst']
root_doc = 'index'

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
