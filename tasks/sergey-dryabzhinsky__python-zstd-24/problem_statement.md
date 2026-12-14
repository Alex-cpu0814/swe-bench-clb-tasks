1.3.4 has negative levels
Thank you for supporting 1.3.4! It now has negative levels, so:

    if (level <= 0) level=ZSTD_DEFAULT_CLEVEL;

Is not so helpful! I tried fixing this, changing level to be an int_32 etc but I ended up with negative levels getting worse as they got more negative, and it's unclear if that's supposed to be the case?
