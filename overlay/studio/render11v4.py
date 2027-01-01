"""Scene worker for the Misc-only cut. No channel portraits are part of this POV."""
from episodes.ep11v4 import frame
from episodes.pov_acting import performance, texs
from library.actions import setup, font
from check_routes11v4 import pixels


def portrait_icons():
    # The other episodes' icon generator would construct unrelated stock faces.
    pass


def finish(im, f):
    pixels(f, im)
    from lighting_qa11v5 import record
    record(f, im)
    return im
