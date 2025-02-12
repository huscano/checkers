class Config:
    verbose = False
    debug = False

    @classmethod
    def set_verbose(cls, value: bool):
        cls.verbose = value

    @classmethod
    def set_debug(cls, value: bool):
        cls.debug = value