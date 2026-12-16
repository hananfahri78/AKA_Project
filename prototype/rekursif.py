def pangkat_cepat_rekursif(x, n):

    if n == 0:
        return 1.0, 0

    setengah, ops = pangkat_cepat_rekursif(x, n // 2)

    hasil = setengah * setengah
    ops += 1

    if n % 2 == 1:
        hasil = hasil * x
        ops += 1

    return hasil, ops