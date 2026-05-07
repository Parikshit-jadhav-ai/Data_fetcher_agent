class FetcherError(Exception):
    """base for anything this agent throws"""

class SourceUnavailable(FetcherError):
    pass

class MappingError(FetcherError):
    pass

class BadConfig(FetcherError):
    pass
