"""Generate the single-service landing pages.

Run with: npm run pages

The header, icon sprite, footer and WhatsApp button are copied from services.html,
so edit those there and re-run. Edit page copy in PAGES below, not in the generated
HTML. Copy must stay true: no invented prices, clients, projects or turnaround times.
"""
import html
import json
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.bantupools.co.za/"
AREAS = ["Sandton", "Randburg", "Fourways", "Midrand", "Roodepoort", "Bryanston", "Soweto"]

PAGES = [
    {
        "slug": "green-pool-cleaning-johannesburg",
        "name": "Green pool rescue",
        "service_type": "Green pool cleaning",
        "title": "Green Pool Cleaning in Johannesburg | Bantu Pools",
        "description": "Pool gone green? Bantu Pools clears algae, vacuums out debris and rebalances the water across Johannesburg. WhatsApp a photo for a free quote.",
        "h1": ("Green pool cleaning", "in Johannesburg."),
        "lead": "From a light green tint to water you can't see through: we treat the algae, clear the debris and get the chemistry back in balance.",
        "cta": "Send a photo of my pool",
        "message": "Hi Bantu Pools, my pool has gone green. I'd like a free quote and can send a photo.",
        "image": ("pool-before-800.webp", "pool-before-800.webp 800w, assets/img/pool-before-1280.webp 1280w",
                  "Illustration of a neglected swimming pool with dark green water and floating leaves"),
        "intro_title": "Why pools turn green",
        "intro": [
            "Green water is nearly always algae. It takes hold when free chlorine runs out, and warm weather, strong sun and a pump that isn't running long enough all speed that up.",
            "On the Highveld, summer thunderstorms add to it. Rain dilutes the pool chemicals, while run-off, dust and leaves use up the chlorine that's left. A pool that looked fine on Friday can be green after a stormy weekend.",
        ],
        "checks_title": "What a rescue includes",
        "checks": [
            ("Water test first", "We check chlorine, pH and stabiliser before adding anything, because shock treatment works poorly when the pH is too high."),
            ("Debris out", "Leaves and sludge are removed so they don't keep using up the chlorine."),
            ("Shock and brush", "We dose for the algae and brush walls, steps and corners to break it loose."),
            ("Filter and rebalance", "The filter is cleaned as it catches dead algae, then the water is balanced for swimming."),
        ],
        "steps_title": "How bad is it?",
        "steps": [
            ("Light green", "You can still see the bottom. This is usually the quickest to turn around, as long as the pump and filter are working."),
            ("Dark green", "The floor has disappeared. Expect repeated brushing, filter cleaning and dosing over several days."),
            ("Black or swampy", "There's likely a thick layer of leaves and sludge. We assess whether to treat the water or partly drain it."),
        ],
        "faq": [
            ("How long does it take to clear a green pool?", "Most pools are clear within a few days of treatment. Very dark water, heavy debris or a weak filter can make it take longer, and we'll tell you that when we quote."),
            ("Do you have to drain the pool?", "Usually not. Draining wastes water, and an empty shell can crack or lift if there's groundwater underneath. We only suggest it when the water can't reasonably be saved."),
            ("Can I swim in a green pool?", "No. Low chlorine lets bacteria grow, and you can't see someone in trouble below the surface. Keep children and pets away until the water is clear and tests in range."),
            ("How do I stop it going green again?", "Keep chlorine and pH in range, run the pump long enough each day in summer, and test after heavy rain. A weekly service covers this for you."),
            ("What does it cost?", "It depends on pool size and how far gone the water is. Send a photo on WhatsApp and you'll usually have a free quote the same day."),
        ],
    },
    {
        "slug": "pool-pump-repairs-johannesburg",
        "name": "Pool pump repairs",
        "service_type": "Pool pump repair",
        "title": "Pool Pump Repairs in Johannesburg | Bantu Pools",
        "description": "Noisy, leaking or dead pool pump? Bantu Pools diagnoses and repairs pool pumps and filters across Johannesburg. Free quotes on WhatsApp.",
        "h1": ("Pool pump repairs", "in Johannesburg."),
        "lead": "Noisy, leaking, tripping the power or not starting at all. We find the fault, tell you whether it's worth repairing, and quote before any work starts.",
        "cta": "Get my pump looked at",
        "message": "Hi Bantu Pools, I need help with my pool pump. I can send a photo or video.",
        "image": ("team-service-960.webp", "team-service-640.webp 640w, assets/img/team-service-960.webp 960w",
                  "Illustration of a pool crew at work, with one person checking the pump and pipework"),
        "intro_title": "Don't leave a faulty pump",
        "intro": [
            "The pump moves water through the filter and spreads the chemicals. When it stops, the water stands still, and in summer it can start turning green within days.",
            "Small faults also grow. A worn shaft seal that drips today can let water into the motor bearings, which turns a small repair into a new motor.",
        ],
        "checks_title": "Pump problems we look at",
        "checks": [
            ("Won't start or only hums", "Often a failed capacitor, a jammed impeller or a power supply fault."),
            ("Screeching or grinding", "Usually worn motor bearings. Rattling can also mean debris in the impeller."),
            ("Leaking underneath", "Commonly a worn shaft seal, a cracked housing or a loose union."),
            ("Weak flow or air bubbles", "Can be a blocked basket, a dirty filter, low water or an air leak on the suction side."),
        ],
        "steps_title": "Check these first",
        "steps": [
            ("Water level", "It should sit about halfway up the skimmer opening. Any lower and the pump can suck in air."),
            ("Baskets", "Switch the pump off, then empty the skimmer and pump baskets. Check that the pump lid seal is clean and seated."),
            ("Tripped power", "If the pump trips the power again after one reset, leave it off. Water and electricity need a professional."),
        ],
        "faq": [
            ("Should I repair or replace my pool pump?", "A seal, capacitor or basket is usually worth repairing. If the motor has burnt out on an old pump, replacement can make more sense. We'll explain both before you decide."),
            ("Why does my pool pump keep tripping the electricity?", "Often water has got into the motor or a connection, or the motor is failing. Leave it switched off until it's been checked. Faults in the house wiring need a registered electrician."),
            ("How long should my pump run each day?", "It depends on the pump, pipework and pool size. Many home pools need roughly 6 to 8 hours a day in summer and less in winter. We can suggest a schedule for yours."),
            ("Do you also fix pool filters?", "Yes. We clean filters and replace filter sand. A clogged filter causes weak flow that is easily mistaken for a failing pump."),
            ("What should I send for a quote?", "A photo of the pump and its label, plus a short video if it's making a noise. That often tells us a lot before we visit."),
        ],
    },
    {
        "slug": "pool-leak-detection-johannesburg",
        "name": "Pool leak detection",
        "service_type": "Swimming pool leak detection",
        "title": "Pool Leak Detection in Johannesburg | Bantu Pools",
        "description": "Pool losing water? Try our simple bucket test, then let Bantu Pools pressure test and find the leak. Johannesburg and surrounds, free quotes.",
        "h1": ("Pool leak detection", "in Johannesburg."),
        "lead": "Topping up more than you should? Start with the free bucket test below. If it points to a leak, we'll track down where the water is going.",
        "cta": "Ask about a leak",
        "message": "Hi Bantu Pools, I think my pool is leaking. I'd like a free quote.",
        "image": ("repairs-960.webp", "repairs-640.webp 640w, assets/img/repairs-960.webp 960w",
                  "Illustration of gloved hands sealing a crack in the tiles at a pool waterline"),
        "intro_title": "Leak or evaporation?",
        "intro": [
            "Every pool loses some water to the air. Dry Highveld weather, wind, sun and heating all increase it, and so do splashing and backwashing.",
            "A leak keeps going whatever the weather. Left alone, it runs up the water bill, throws off the chemical balance and can wash away the soil that supports the shell and paving.",
        ],
        "checks_title": "Where pools usually leak",
        "checks": [
            ("Pipes and fittings", "We pressure test the lines to find water loss you can't see from above."),
            ("Skimmer", "The joint between the skimmer and the pool wall can open up as the ground moves."),
            ("Shell and tiles", "Cracks in the plaster, loose tiles and gaps around lights and inlets."),
            ("Pump and filter", "Dripping seals, unions and valves, or water escaping through the backwash line."),
        ],
        "steps_title": "The 24-hour bucket test",
        "steps": [
            ("Set it up", "Put a bucket on the top step and fill it with pool water to the same level as the pool. Weigh it down if it floats."),
            ("Mark and wait", "Mark the water level inside the bucket and the pool level outside it. Leave both for 24 hours, with no swimming, topping up or rain."),
            ("Compare", "If both dropped the same, it's evaporation. If the pool dropped more, you probably have a leak."),
        ],
        "faq": [
            ("How do I know if my pool is leaking?", "Do the bucket test above. Other signs are soggy ground near the pool, air bubbles at the inlets, lifting paving, or an unexplained rise in your water bill."),
            ("Can I narrow down where the leak is?", "Repeat the test with the pump on and then off. If the pool loses more with the pump on, suspect the pipework or equipment. If the loss is the same, the shell or fittings are more likely."),
            ("Will you have to dig up my paving?", "Not to find out whether a pipe is leaking, since pressure testing is done from the pool and pump. If a buried pipe needs repair, some lifting may be needed, and we'd quote it first."),
            ("Should I drain the pool while I wait?", "No. An empty pool can crack or lift out of the ground. Keep the water above the skimmer if you can, and switch the pump off if the level falls below it."),
            ("What does leak detection cost?", "It depends on the pool and where the water seems to be going. WhatsApp us your bucket test result and a few photos for a free quote."),
        ],
    },
    {
        "slug": "pool-resurfacing-johannesburg",
        "name": "Pool resurfacing",
        "service_type": "Swimming pool resurfacing",
        "title": "Pool Resurfacing & Marbelite in Johannesburg | Bantu Pools",
        "description": "Rough, stained or cracked pool surface? Bantu Pools replasters in marble, quartz and pebble finishes across Johannesburg. Free quotes on WhatsApp.",
        "h1": ("Pool resurfacing", "in Johannesburg."),
        "lead": "Rough walls, stains that won't brush off, or plaster coming away. We resurface tired pools in marble plaster (marbelite), quartz or pebble.",
        "cta": "Plan my resurfacing",
        "message": "Hi Bantu Pools, I'd like a free quote to resurface my pool. I can send photos.",
        "image": ("construction-960.webp", "construction-640.webp 640w, assets/img/construction-960.webp 960w",
                  "Illustration of two workers preparing the inside of an empty pool for a new surface"),
        "intro_title": "When a pool needs a new surface",
        "intro": [
            "Pool plaster wears out. Years of sun, chemicals and unbalanced water leave it rough, and rough plaster holds algae and dirt, so the pool gets harder to keep clean.",
            "If it scratches feet, shows grey patches, sounds hollow when tapped or stays stained after a proper clean, more chemicals won't fix it. It's time to look at the surface.",
        ],
        "checks_title": "Your finish options",
        "checks": [
            ("Marble plaster", "The classic smooth finish, known locally as marbelite. Usually the most affordable of the three."),
            ("Quartz", "Plaster mixed with quartz for a harder-wearing surface and more colour choice."),
            ("Pebble", "A textured, natural look that wears well. It feels rougher underfoot than plaster."),
            ("Tiles, coping and lights", "With the pool empty, it's a good time to redo waterline tiles, repair coping or add LED lights."),
        ],
        "steps_title": "How resurfacing works",
        "steps": [
            ("Drain and prepare", "The pool is drained with care, loose plaster is chipped off, and cracks are inspected and repaired."),
            ("Apply the finish", "The new surface goes on in one continuous job, so there are no visible joins."),
            ("Fill and balance", "The pool is filled without stopping, then the water is balanced and brushed while the new surface cures."),
        ],
        "faq": [
            ("How long does a new pool surface last?", "Often around 10 years or more for plaster, and longer for quartz or pebble. Water balance makes the biggest difference: acidic water eats into any cement-based finish."),
            ("What is the difference between marbelite and pebble?", "Marbelite is smooth and usually cheaper, but shows stains sooner. Pebble is textured and harder-wearing, and usually costs more."),
            ("Can you patch it instead?", "Small damaged areas can be patched, though the patch rarely matches the older colour. If plaster is loose in several places, resurfacing is normally better value."),
            ("When is the best time to resurface?", "Johannesburg's dry winter suits it well: there's less rain to interrupt the work, and the pool is ready for summer."),
            ("How soon can we swim?", "Once the pool is full and the water is balanced. New plaster needs extra brushing and testing in its first few weeks, and we'll explain what to do."),
        ],
    },
]

e = html.escape


def icon(name):
    return f'<svg class="icon" aria-hidden="true"><use href="#i-{name}"/></svg>'


def whatsapp(message):
    return "https://wa.me/27836883238?text=" + urllib.parse.quote(message, safe="")


def button(page, extra="btn--whatsapp"):
    return (f'<a href="{whatsapp(page["message"])}" class="btn {extra}" target="_blank" '
            f'rel="noopener noreferrer">{icon("whatsapp")} {e(page["cta"])}</a>')


def json_ld(page, url):
    graph = [
        {
            "@type": "Service",
            "@id": url + "#service",
            "name": f'{page["name"]} in Johannesburg',
            "serviceType": page["service_type"],
            "description": page["description"],
            "url": url,
            "provider": {
                "@type": "HomeAndConstructionBusiness",
                "@id": SITE + "#business",
                "name": "Bantu Pools",
                "telephone": "+27836883238",
                "email": "bantupools@gmail.com",
                "url": SITE,
            },
            "areaServed": [{"@type": "City", "name": "Johannesburg"}]
            + [{"@type": "Place", "name": a} for a in AREAS],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "Services", "item": SITE + "services.html"},
                {"@type": "ListItem", "position": 3, "name": page["name"], "item": url},
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def head(template, page, url):
    """Reuse the services.html <head>, swapping the page-specific tags."""
    out = template[: template.index("<body")]
    title, desc = e(page["title"]), e(page["description"])
    swaps = [
        (r"<title>.*?</title>", f"<title>{title}</title>"),
        (r'(<meta name="description" content=")[^"]*', rf"\g<1>{desc}"),
        (r'(<link rel="canonical" href=")[^"]*', rf"\g<1>{url}"),
        (r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{title}"),
        (r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{desc}"),
        (r'(<meta property="og:url" content=")[^"]*', rf"\g<1>{url}"),
    ]
    for pattern, replacement in swaps:
        out, count = re.subn(pattern, replacement, out, flags=re.S)
        assert count == 1, f"{pattern}: matched {count} times in services.html"
    first = out.index('<script type="application/ld+json">')
    last = out.rindex("</script>", 0, out.index("<!-- Fonts")) + len("</script>")
    return out[:first] + f'<script type="application/ld+json">\n{json_ld(page, url)}\n  </script>' + out[last:]


def main_html(page):
    src, srcset, alt = page["image"]
    intro = "\n".join(f"              <p>{e(p)}</p>" for p in page["intro"])
    checks = "\n".join(f"""            <div class="check reveal">
              <div class="check__icon">{icon("check")}</div>
              <div>
                <h3 class="check__title">{e(t)}</h3>
                <p class="check__desc">{e(d)}</p>
              </div>
            </div>""" for t, d in page["checks"])
    steps = "\n".join(f"""          <li class="step reveal">
            <h3 class="step__title">{e(t)}</h3>
            <p class="step__desc">{e(d)}</p>
          </li>""" for t, d in page["steps"])
    faq = "\n".join(f"""          <details class="faq__item">
            <summary class="faq__q">{e(q)}</summary>
            <p class="faq__a">{e(a)}</p>
          </details>""" for q, a in page["faq"])
    related = "\n".join(
        f'            <li><a class="link-arrow" href="{p["slug"]}.html">{e(p["name"])} {icon("arrow-right")}</a></li>'
        for p in PAGES if p is not page)
    return f"""  <main id="main">

    <section class="page-hero">
      <div class="container">
        <nav class="crumbs" aria-label="Breadcrumb">
          <ol>
            <li><a href="index.html">Home</a></li>
            <li><a href="services.html">Services</a></li>
            <li aria-current="page">{e(page["name"])}</li>
          </ol>
        </nav>
        <h1 class="page-hero__title">{e(page["h1"][0])} <span class="tint">{e(page["h1"][1])}</span></h1>
        <p class="page-hero__desc">{e(page["lead"])}</p>
        <div class="page-hero__actions">
          {button(page)}
          <a href="tel:+27836883238" class="btn btn--ghost">{icon("phone")} 083 688 3238</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="panel__header">
          <figure class="service-figure">
            <div class="panel__media">
              <img src="assets/img/{src}" srcset="assets/img/{srcset}" sizes="(max-width: 1024px) 100vw, 50vw" alt="{e(alt)}" width="960" height="536" loading="lazy" decoding="async">
            </div>
            <figcaption>Illustrative image</figcaption>
          </figure>
          <div class="panel__info">
              <h2>{e(page["intro_title"])}</h2>
{intro}
          </div>
        </div>

        <h2 class="service-subhead">{e(page["checks_title"])}</h2>
        <div class="checks">
{checks}
        </div>
      </div>
    </section>

    <section class="section section--alt">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">{e(page["steps_title"])}</h2>
        </div>
        <ol class="steps" role="list">
{steps}
        </ol>
      </div>
    </section>

    <section class="section" aria-labelledby="faq-heading">
      <div class="container">
        <div class="section-head section-head--center">
          <h2 class="section-title" id="faq-heading">Common questions</h2>
        </div>
        <div class="faq">
{faq}
        </div>
      </div>
    </section>

    <section class="section section--alt">
      <div class="container service-links">
        <div>
          <h2 class="section-title">Where we work</h2>
          <p class="section-sub">We're based in Johannesburg and cover {", ".join(AREAS[:-1])}, {AREAS[-1]} and surrounds. Send us your suburb and we'll confirm.</p>
        </div>
        <div>
          <h2 class="section-title">Other services</h2>
          <ul role="list">
{related}
            <li><a class="link-arrow" href="services.html">All pool services {icon("arrow-right")}</a></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="cta section" id="contact">
      <div class="container">
        <div class="cta__panel">
          <div class="cta__content">
            <h2 class="cta__title">Get a free quote.</h2>
            <p class="cta__desc">Send a photo and your suburb on WhatsApp. We usually reply with a price the same day.</p>
            <div class="cta__actions">
              {button(page, "btn--white btn--lg")}
              <a href="tel:+27836883238" class="btn btn--ghost btn--lg">{icon("phone")} 083 688 3238</a>
            </div>
            <p class="cta__note">No call-out fee for quotes · Mon–Sat, 07:00–17:00 · Emergency call-outs 24/7</p>
          </div>
        </div>
      </div>
    </section>
  </main>"""


def build():
    with open(os.path.join(ROOT, "services.html"), encoding="utf-8") as fh:
        template = fh.read()
    before = template[template.index("<body"): template.index('  <main id="main">')]
    before = before.replace(' aria-current="page"', "")
    after = template[template.index("</main>") + len("</main>"):]
    after = re.sub(r'href="#(cleaning|repairs|renovations)"', r'href="services.html#\1"', after)
    for page in PAGES:
        name = page["slug"] + ".html"
        content = head(template, page, SITE + name) + before + main_html(page) + after
        with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        print(f'{name}: title {len(page["title"])}, description {len(page["description"])}')


if __name__ == "__main__":
    build()
