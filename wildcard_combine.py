class ContainsAnyDict(dict):
    def __contains__(self, key):
        return True

    def __getitem__(self, key):
        try:
            return dict.__getitem__(self, key)
        except KeyError:
            return ("STRING", {"forceInput": True})


class NDBX_StringCombine:
    CATEGORY = "Nodebox"
    DESCRIPTION = (
        "Combines any number of connected text inputs into a single string, "
        "wrapped with editable prefix/separator/suffix. "
        "Only connected, non-empty inputs are included. "
        "New option sockets appear automatically as you connect wires."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prefix": ("STRING", {"default": ""}),
                "separator": ("STRING", {"default": ""}),
                "suffix": ("STRING", {"default": ""}),
            },
            "optional": ContainsAnyDict({
                "option_1": ("STRING", {"forceInput": True}),
            })
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("combined_text",)
    FUNCTION = "execute"

    def execute(self, prefix="", separator="", suffix="", **kwargs):
        keys = sorted(
            (k for k in kwargs if k.startswith("option_")),
            key=lambda k: int(k.split("_")[1])
        )
        values = [str(kwargs[k]) for k in keys if kwargs[k]]

        if not values:
            return ("",)

        prefix = "" if prefix is None else str(prefix)
        separator = "" if separator is None else str(separator)
        suffix = "" if suffix is None else str(suffix)

        combined = prefix + separator.join(values) + suffix
        return (combined,)

    @classmethod
    def VALIDATE_INPUTS(cls, input_types):
        return True


class NDBX_WildcardCombine(NDBX_StringCombine):
    DESCRIPTION = (
        "Combines any number of connected text inputs into a single ComfyUI "
        "wildcard group: {option_1|option_2|option_3}, "
        "Only connected, non-empty inputs are included. "
        "New option sockets appear automatically as you connect wires."
    )

    RETURN_NAMES = ("wildcard_text",)

    @classmethod
    def INPUT_TYPES(cls):
        types = super().INPUT_TYPES()
        del types["required"]["prefix"]
        del types["required"]["separator"]
        del types["required"]["suffix"]
        return types

    def execute(self, **kwargs):
        return super().execute(prefix="{", separator="|", suffix="},", **kwargs)


NODE_CLASS_MAPPINGS = {
    "NDBX_StringCombine": NDBX_StringCombine,
    "NDBX_WildcardCombine": NDBX_WildcardCombine,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "NDBX_StringCombine": "String Combine",
    "NDBX_WildcardCombine": "Wildcard Combine",
}
