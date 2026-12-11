from processpdf_agent.pdf.helpers import _clean_text, _clean_code


def test_clean_text():
    text = "Beginner■Friendly step■by■step"

    result = _clean_text(text)

    expected = "Beginner-Friendly step-by-step"

    print("TEXT RESULT   :", repr(result))
    print("TEXT EXPECTED :", repr(expected))

    assert result == expected


def test_clean_code():
    code = 'def test():\n    print("hello")\n'

    result = _clean_code(code)

    expected = 'def test():\n    print("hello")\n'

    print("CODE RESULT   :", repr(result))
    print("CODE EXPECTED :", repr(expected))
    print("RESULT LENGTH :", len(result))
    print("EXPECTED LEN  :", len(expected))

    assert result == expected


if __name__ == "__main__":
    test_clean_text()
    test_clean_code()

    print("All PDF helper tests passed.")