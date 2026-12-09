import sys
import traceback


class CustomException(Exception):
    # attributes
    # methods
    # special member (constructor)

    def __init__(self, error_message, error_detail=None):
        # normalize message
        normal_message = str(error_message)

        exc_value = exc_type = exc_tb = None

        # checking exception types
        if error_detail is None:
            exc_value, exc_type, exc_tb = sys.exc_info()
        else:
            if hasattr(error_detail, "exc_info"):  # CustomException("divison error", sys)
                exc_value, exc_type, exc_tb = error_detail.exc_info()
            # CustomException("divison error",e)
            elif isinstance(error_detail, BaseException):
                exc_value, exc_type, exc_tb = error_detail, type(
                    error_detail), error_detail.__traceback__
            else:
                exc_value, exc_type, exc_tb = sys.exc_info()

        # walk through last trace back
        last_tb = exc_tb  # [login(),validation(),authentication()]
        while last_tb and last_tb.tb_next:  # authem]ntication()
            last_tb = last_tb.tb_next  # authentication()

        # setting all [properties from lasttraceback
        self.file_name = last_tb.tb_frame.f_code.co_filename
        self.line_no = last_tb.tb_lineno
        self.error_message = normal_message

        if exc_type and exc_tb:
            self.traceback_str = " ".join(
                traceback.format_exception(*sys.exc_info()))
        else:
            self.traceback_str = ""

        super().__init__(self.__str__())

    def __str__(self):
        return f"""
            Error in {self.file_name} at line num {self.line_no}
            Message: {self.error_message}
            Traceback: {self.traceback_str}
        """


# try:
#     a = 2/0
# except Exception as e:
#     obj = CustomException("divison error", sys)
#     print(obj)
#     # obj = CustomException("divison error")
#     # obj = CustomException("divison error", e)
#     # obj = CustomException(e, sys)
#     # obj = CustomException(e)
#     # obj = CustomException("divison error", "error")
#     # obj=CustomException(e)


# # dunder methoods or magic methods
# # __init__
# # __str__
