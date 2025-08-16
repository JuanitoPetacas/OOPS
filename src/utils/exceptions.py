class EmailProcessorException(Exception):
    """Excepción base para el procesador de emails"""

    pass


class AuthenticationException(EmailProcessorException):
    """Error de autenticación"""

    pass


class SharePointException(EmailProcessorException):
    """Error de operaciones SharePoint"""

    pass


class EmailServiceException(EmailProcessorException):
    """Error del servicio de email"""

    pass
