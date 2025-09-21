import math
import random
import string


def random_email(email_len=10, domain: str = "protectimus.com", negative=False):
    email_len = (100 - (len(domain) + 1)) if str(email_len).lower() == "max" else email_len
    s = string.ascii_lowercase
    r_num = random.randint(1, 999)

    if 1 <= email_len < 4:
        r_s = "".join(random.choice(s) for i in range(email_len))
        email = f"{r_s}@{domain}"
    elif email_len <= 0:
        raise Exception("Length cannot be <= 0")
    elif (email_len + len(domain)) > 100 and not negative:
        raise Exception(f"Email length cannot be > 100. Current length: {email_len + len(domain)}")
    else:
        r_s = "".join(random.choice(s) for i in range(email_len - len(str(r_num))))
        email = f"{r_s}{str(r_num)}@{domain}"

    return email


def random_password(pass_len=16, negative=False):
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    sp_symbols = "~!@#$%^&*()_+-=,./?*|"
    password = ""

    if pass_len < 8 and not negative:
        raise Exception("Min length is 8")
    elif pass_len > 100 and not negative:
        raise Exception("That's too big. Max length is 100")
    else:
        for i in range(math.ceil(pass_len / 4)):
            r_num = random.randint(0, 9)
            r_lower = "".join(random.choice(lower))
            r_upper = "".join(random.choice(upper))
            r_sp = "".join(random.choice(sp_symbols))
            password += str(r_num) + r_lower + r_sp + r_upper

    return password[:pass_len]


def random_name(name_len=8):
    s = "".join(random.choice(string.ascii_lowercase) for i in range(name_len))
    name = str(random.randint(0, 999)) + s if name_len > 3 else s

    return name[:name_len] if name_len > 3 else name


def random_phone(phone_len: int = None, with_plus=False, country_code="1"):
    """
    :param phone_len: if None - will create with random length from 10 to 15
    :param with_plus: add + at the beginning
    :param country_code: your country code at the beginning
    """
    phone = ("+" if with_plus else "") + country_code + ''.join(
        random.choice(string.digits) for i in range(
            phone_len if phone_len else random.randint(10 - len(country_code), 15 - len(country_code))
        )
    )
    phone = ("+1" if with_plus else "1") + (phone[2:] if with_plus else phone[1:]) if phone.startswith(("0", "+0")) \
        else phone

    return phone


def parse_phone(phone):
    return phone.removeprefix("+").replace(" ", "").replace("-", "").replace("(", "").replace(")", "")


def random_time():
    hour = str(random.randint(0, 23))
    hour = "0" + hour if len(hour) == 1 else hour

    minute = str(random.randint(0, 59))
    minute = "0" + minute if len(minute) == 1 else minute

    t = f"{hour}:{minute}"
    t = "23:58" if t == "23:59" else t

    return t


def random_ip(size: int = 1):
    if size <= 0:
        raise Exception("Must be >= 1")

    elif size == 1:
        ip = f"{random.randint(1, 254)}.{random.randint(0, 254)}.{random.randint(0, 254)}.{random.randint(0, 254)}"
        return ip

    else:
        ips = []
        for i in range(size):
            ip = f"{random.randint(1, 254)}.{random.randint(0, 254)}.{random.randint(0, 254)}.{random.randint(0, 254)}"
            ips.append(ip)
        return ips


def random_number_with_n_digits(n=6, return_str=False):
    start = 10 ** (n - 1)
    end = (10 ** n) - 1

    return str(random.randint(start, end)) if return_str else random.randint(start, end)


def mask_string(s):
    if not isinstance(s, str):
        return s

    mask = "*" * (len(s) - 4)
    return s[:2] + mask + s[-2:]
