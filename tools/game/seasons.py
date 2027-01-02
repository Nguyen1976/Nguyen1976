"""Which season the pop-up book is in. Winter lasts from December until Tết, spring from Tết until the end of May, and summer and autumn have three months each, so every day has a season, and the plain book is only what they all start from.
On top of that there are the feasts: the day of the Kitchen Gods, Tết, the Hùng Kings' day, Tết Đoan Ngọ, Thất Tịch and Trung thu, the Mid-Autumn Festival, follow the moon, Earth Hour is a Saturday in March, and the first and the thirtieth of April, the National Day, Halloween, Teachers' Day and Christmas have dates of their own."""
import datetime
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from game.aprilfools import AprilFools  # noqa: E402
from game.autumn import Autumn  # noqa: E402
from game.book import Season  # noqa: E402
from game.doanngo import DoanNgo  # noqa: E402
from game.earthhour import EarthHour  # noqa: E402
from game.gioto import GioTo  # noqa: E402
from game.halloween import Halloween  # noqa: E402
from game.midautumn import MidAutumn  # noqa: E402
from game.nhagiao import NhaGiao  # noqa: E402
from game.noel import Noel  # noqa: E402
from game.ongtao import OngTao  # noqa: E402
from game.quockhanh import QuocKhanh  # noqa: E402
from game.spring import Spring  # noqa: E402
from game.summer import Summer  # noqa: E402
from game.tet import Tet  # noqa: E402
from game.thattich import ThatTich  # noqa: E402
from game.thongnhat import ThongNhat  # noqa: E402
from game.winter import Winter  # noqa: E402

HANOI = datetime.timedelta(hours=7)
DRESS = {"": Season(), "tet": Tet(), "spring": Spring(), "summer": Summer(), "midautumn": MidAutumn(), "autumn": Autumn(), "noel": Noel(), "winter": Winter(), "aprilfools": AprilFools(), "gioto": GioTo(), "halloween": Halloween(), "ongtao": OngTao(), "earthhour": EarthHour(), "thongnhat": ThongNhat(), "doanngo": DoanNgo(), "thattich": ThatTich(), "quockhanh": QuocKhanh(), "nhagiao": NhaGiao()}


def new_moon(k):
    """The k-th new moon since 6 January 2000, in UTC, to within a few minutes (Meeus, Astronomical Algorithms, ch. 49)."""
    t = k / 1236.85
    sun, moon, lat, node = (math.radians(a + b * k) for a, b in ((2.5534, 29.1053567), (201.5643, 385.81693528), (160.7108, 390.67050284), (124.7746, -1.56375588)))
    e = 1 - .002516 * t
    days = (2451550.09766 + 29.530588861 * k + .00015437 * t * t - 2451545 - .0008        # from dynamical time to UTC
            - .4072 * math.sin(moon) + .17241 * e * math.sin(sun) + .01608 * math.sin(2 * moon) + .01039 * math.sin(2 * lat) + .00739 * e * math.sin(moon - sun)
            - .00514 * e * math.sin(moon + sun) + .00208 * e * e * math.sin(2 * sun) - .00111 * math.sin(moon - 2 * lat) - .00057 * math.sin(moon + 2 * lat)
            + .00056 * e * math.sin(2 * moon + sun) - .00042 * math.sin(3 * moon) + .00042 * e * math.sin(sun + 2 * lat) + .00038 * e * math.sin(sun - 2 * lat)
            - .00024 * e * math.sin(2 * moon - sun) - .00017 * math.sin(node))
    return datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=days)


def first_moon(year, month, day):
    """The day of the first new moon from this date on, by the clock in Hanoi."""
    k = math.floor((year - 2000 + (month - 1) / 12) * 12.3685) - 1
    while (new_moon(k) + HANOI).date() < datetime.date(year, month, day):
        k += 1
    return (new_moon(k) + HANOI).date()


def tet(year):
    """The first day of the lunar year."""
    return first_moon(year, 1, 21)


def kitchen_gods(year):
    """Ông Công Ông Táo, the 23rd day of the month before Tết, when the Kitchen Gods leave for heaven."""
    eve = tet(year) - datetime.timedelta(30)
    return first_moon(eve.year, eve.month, eve.day) + datetime.timedelta(22)


def doan_ngo(year):
    """Tết Đoan Ngọ, the fifth day of the fifth lunar month. Up to 2100 this is never wrong."""
    return first_moon(year, 5, 23) + datetime.timedelta(4)


def that_tich(year):
    """Thất Tịch, the seventh day of the seventh lunar month. Up to 2100 this is never wrong."""
    return first_moon(year, 7, 25) + datetime.timedelta(6)


def mid_autumn(year):
    """The full moon of the eighth lunar month, which is its fifteenth day. Up to 2100 this is a month late only in 2052, when that month comes twice."""
    return first_moon(year, 8, 25) + datetime.timedelta(14)


def hung_kings(year):
    """Giỗ Tổ, the tenth day of the third lunar month. Up to 2100 this is a month late only in 2061 and 2080."""
    return first_moon(year, 3, 23) + datetime.timedelta(9)


def easter(year):
    """Easter Sunday (Butcher's rule)."""
    a, (b, c) = year % 19, divmod(year, 100)
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    month, day = divmod(h + l - 7 * ((a + 11 * h + 22 * l) // 451) + 114, 31)
    return datetime.date(year, month, day + 1)


def earth_hour(year):
    """The last Saturday of March, or the one before if that is the day before Easter."""
    day = datetime.date(year, 3, 31)
    day -= datetime.timedelta((day.weekday() + 2) % 7)
    return day - datetime.timedelta(7 * (day + datetime.timedelta(1) == easter(year)))


def season(today):
    """The Kitchen Gods have the week that ends with the day they leave; it is Tết from the next morning to the tenth of the first month; spring follows until the end of May, then come summer, which is June, July and August, and autumn until the end of November;
    Earth Hour has the week that ends with it; the bronze drum is there for the first ten days of the third lunar month, the last of which is the Hùng Kings' day; the train for the thirtieth of April runs from the 24th to the first of May, and waits for the drum if they meet; the caterpillar has the week that ends with the fifth day of the fifth lunar month, and the crows the one that ends with the seventh of the seventh; the parade for the National Day goes by from 30 August to 4 September, and lanterns, which make way for it, are out from ten days before the full moon to two days after;
    the pumpkins come for the last eight days of October, and the blackboard for the week that ends with Teachers' Day, the twentieth of November; winter is from December until the week of the Kitchen Gods, with Christmas in between, from 12 to 26 December. The first of April goes before everything else."""
    if (today.month, today.day) == (4, 1):
        return "aprilfools"
    if today.month == 12:
        return "noel" if 12 <= today.day <= 26 else "winter"
    if today.month == 10 and today.day >= 24:
        return "halloween"
    if today.month == 11 and 14 <= today.day <= 20:
        return "nhagiao"
    if 0 <= (earth_hour(today.year) - today).days <= 6:
        return "earthhour"
    if 0 <= (hung_kings(today.year) - today).days <= 9:
        return "gioto"
    if (4, 24) <= (today.month, today.day) <= (5, 1):
        return "thongnhat"
    if 0 <= (doan_ngo(today.year) - today).days <= 6:
        return "doanngo"
    if 0 <= (that_tich(today.year) - today).days <= 6:
        return "thattich"
    if (8, 30) <= (today.month, today.day) <= (9, 4):
        return "quockhanh"
    if (today - tet(today.year)).days <= 9:
        left = (kitchen_gods(today.year) - today).days
        return "tet" if left < 0 else "ongtao" if left <= 6 else "winter"
    return "midautumn" if -10 <= (today - mid_autumn(today.year)).days <= 2 else "spring" if today.month <= 5 else "summer" if today.month <= 8 else "autumn"
