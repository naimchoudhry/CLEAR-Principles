"""Requirement 3: self-contained pages (clause 3.1)."""
import random
import unittest

from fixtures import env, gen
from fixtures.pagecheck import (BAD_ATTRS, BAD_TAGS, LEGACY_ATTRS, LEGACY_TAGS, PAGES, Doc, css_urls, external_problems, load_docs,
                                missing_url_fragments)


def _check(html):
    return external_problems(Doc(html))


class SelfContained(unittest.TestCase):
    # clear-clause: site#3.1
    def test_pages_load_nothing_but_themselves(self):
        """site#3.1: the pages load no script, style sheet, image, font, frame or media from outside themselves"""
        probs = dict((n, external_problems(d)) for n, d in load_docs("3.1").items())
        self.assertEqual(probs, dict((n, []) for n in PAGES), "clause 3.1: expected no outside resource, got %r" % probs)

    # clear-clause: site#3.1
    def test_no_src_srcset_poster_or_data_attribute(self):
        """site#3.1: no element has a src, srcset, poster or data attribute"""
        found = [(n, t, a) for n, d in load_docs("3.1").items() for t, attrs, _ in d.elements for a, _v in attrs if a in BAD_ATTRS]
        self.assertEqual(found, [], "clause 3.1: expected no src, srcset, poster or data attribute, got %r" % found)

    # clear-clause: site#3.1
    def test_no_link_base_iframe_object_or_embed_element(self):
        """site#3.1: there is no link, base, iframe, object or embed element"""
        found = [(n, t) for n, d in load_docs("3.1").items() for t, _a, _h in d.elements if t in BAD_TAGS]
        self.assertEqual(found, [], "clause 3.1: expected no link, base, iframe, object or embed, got %r" % found)

    # clear-clause: site#3.1
    def test_no_other_element_or_attribute_that_loads_a_file(self):
        """site#3.1: no frame, applet or bgsound element and no background, lowsrc, dynsrc or manifest attribute loads a file"""
        found = [(n, t, a) for n, d in load_docs("3.1").items() for t, attrs, _ in d.elements
                 for a, v in attrs if (a in LEGACY_ATTRS and v.strip() != "") or t in LEGACY_TAGS]
        self.assertEqual(found, [], "clause 3.1: expected nothing that loads a file, got %r" % found)

    # clear-clause: site#3.1
    def test_no_import_in_a_style(self):
        """site#3.1: no style has an @import"""
        found = []
        for n, d in load_docs("3.1").items():
            texts = d.style_texts + [v for _t, attrs, _h in d.elements for a, v in attrs if a == "style"]
            if any("@import" in t.lower() for t in texts):
                found.append(n)
        self.assertEqual(found, [], "clause 3.1: expected no @import, got one in %r" % found)

    # clear-clause: site#3.1
    def test_url_only_names_a_fragment_of_the_same_page(self):
        """site#3.1: every url( in a style or attribute names a fragment of the same page"""
        found = []
        for n, d in load_docs("3.1").items():
            texts = d.style_texts + [v for _t, attrs, _h in d.elements for a, v in attrs]
            found += [(n, a) for t in texts for a in css_urls(t) if not a.startswith("#")]
        self.assertEqual(found, [], "clause 3.1: expected only url(#fragment), got %r" % found)

    # clear-clause: site#3.1
    def test_example_url_fragment_is_allowed(self):
        """site#3.1: fill=url(#dg-h) in an inline SVG is allowed, since it names an element of the page"""
        self.assertEqual(_check('<svg><defs><linearGradient id="dg-h"/></defs><rect fill="url(#dg-h)"/></svg>'), [],
                         "clause 3.1: expected fill=url(#dg-h) to be allowed, got a problem")
        docs = load_docs("3.1")
        uses = [n for n, d in docs.items() if any("url(#dg-h)" in v for _t, attrs, _h in d.elements for _a, v in attrs)]
        self.assertTrue(uses, "clause 3.1: expected a page with fill=\"url(#dg-h)\", got none")
        for n in uses:
            self.assertIn("dg-h", docs[n].ids(), "clause 3.1: expected %s to have an element with id dg-h, got none" % n)
        missing = dict((n, missing_url_fragments(d)) for n, d in docs.items())
        self.assertEqual(missing, dict((n, []) for n in PAGES), "clause 3.1: expected every url(#x) to name an id of its page, got %r" % missing)

    # clear-clause: site#3.1
    def test_example_outside_resources_are_failures(self):
        """site#3.1: script src, img src, link stylesheet and a background url(https://...) are each a failure"""
        a = _check('<script src="app.js"></script>')
        b = _check('<img src="a.png">')
        c = _check('<link rel="stylesheet" href="s.css">')
        d = _check('<style>p { background: url(https://example.com/a.png) }</style>')
        e = _check('<p style="background: url(https://example.com/a.png)">x</p>')
        self.assertTrue(a, "clause 3.1: expected <script src> to be flagged, got no problem")
        self.assertTrue(b, "clause 3.1: expected <img src> to be flagged, got no problem")
        self.assertTrue(c, "clause 3.1: expected <link rel=stylesheet> to be flagged, got no problem")
        self.assertTrue(d, "clause 3.1: expected a style url(https://...) to be flagged, got no problem")
        self.assertTrue(e, "clause 3.1: expected an attribute url(https://...) to be flagged, got no problem")

    # clear-clause: site#3.1
    def test_checker_flags_every_forbidden_form(self):
        """site#3.1: the checker flags every forbidden element, attribute and style form and passes inline code"""
        forbidden = ['<img srcset="a.png 2x">', '<video poster="p.png"></video>', '<object data="x.swf"></object>',
                     '<base href="/">', '<iframe></iframe>', '<embed>', '<style>@import "a.css";</style>',
                     '<style>@IMPORT url(a.css);</style>', '<style>@font-face{src:url("f.woff2")}</style>',
                     '<style>a{background:url( \'x.png\' )}</style>', '<div style="background:url(x.png)"></div>',
                     '<svg><image href="a.png"/></svg>', '<svg><use xlink:href="s.svg#a"/></svg>',
                     '<audio src="a.mp3"></audio>', '<source src="a.webm">', '<track src="a.vtt">',
                     '<style>a{background-image:image-set("a.png" 1x)}</style>', '<style>a{background:url(//x.org/a.png)}</style>',
                     '<div data-x="url(http://x.org/a)"></div>',
                     '<body background="a.png">', '<table background="a.png"></table>', '<img lowsrc="a.png">',
                     '<html manifest="a.appcache">', '<frame src="f.html">', '<applet code="A.class"></applet>',
                     '<bgsound loop="1">']
        allowed = ['<script>var a = 1;</script>', '<style>a{color:red}</style>', '<a href="https://example.com/">x</a>',
                   '<a href="s.css">x</a>', '<svg><defs><g id="q"/></defs><use href="#q"/></svg>',
                   '<div style="background:url(#g)"></div>', '<div data-src="x" data-url="y"></div>', '<body background="">', '<body class="background">',
                   '<meta name="viewport" content="x"><p>url(not a css value in text)</p>', '<script>var u = "url(x)";</script>']
        passed = [h for h in forbidden if not _check(h)]
        flagged = [h for h in allowed if _check(h)]
        self.assertEqual((passed, flagged), ([], []), "clause 3.1: expected every forbidden form flagged and no inline form flagged, got passes %r and flags %r" % (passed, flagged))

    # clear-clause: site#3.1
    def test_checker_property_over_generated_pages(self):
        """site#3.1: over 200 generated pages the checker flags exactly the pages with an outside resource"""
        seed = env.seed()
        rng = random.Random(seed)
        good = ['<script>var x = %d;</script>', '<style>p{color:#%d00}</style>', '<svg><g id="g%d"/><use href="#g%d"/></svg>',
                '<a href="https://example.com/%d">x</a>', '<p data-v="%d">t</p>', '<div style="fill:url(#g%d)"></div>',
                '<img alt="%d">', '<p>url(%d) in text</p>']
        bad = ['<script src="a%d.js"></script>', '<img src="a%d.png">', '<link rel="stylesheet" href="s%d.css">',
               '<style>@import "a%d.css";</style>', '<style>p{background:url(https://e.org/%d.png)}</style>',
               '<iframe></iframe>', '<object data="x%d"></object>', '<embed src="e%d">', '<base href="/%d/">',
               '<video poster="p%d.png"></video>', '<body background="b%d.png">', '<html manifest="m%d">', '<img srcset="a%d.png 2x">', '<div style="background:url(a%d.png)"></div>']
        for i in range(200):
            parts = [rng.choice(good).replace("%d", str(rng.randrange(99))) for _ in range(rng.randrange(0, 5))]
            nbad = rng.choice([0, 0, 1, 2])
            parts += [rng.choice(bad).replace("%d", str(rng.randrange(99))) for _ in range(nbad)]
            rng.shuffle(parts)
            html = "<html><body>%s</body></html>" % "".join(parts)
            self.assertEqual(bool(_check(html)), nbad > 0, "clause 3.1: seed %d case %d: expected flagged=%r, got %r for %r"
                             % (seed, i, nbad > 0, bool(_check(html)), html))


if __name__ == "__main__":
    unittest.main()
