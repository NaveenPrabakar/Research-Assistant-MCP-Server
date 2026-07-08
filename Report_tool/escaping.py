class LatexEscaper:

    specialCharacters = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }

    @classmethod
    def escape(cls, text: str) -> str:
        text = text.replace("\\", "\x00")

        for c, replacement in cls.specialCharacters.items():
            if c == "\\":
                continue

            text = text.replace(c, replacement)

        return text.replace("\x00", r"\textbackslash{}")