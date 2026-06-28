import logging
from typing import Any, Dict, Optional, Callable, Union, List, Tuple, TypeVar
from functools import wraps
from .helper import helper
from .exceptions import (
    PDDIKTIError, APIConnectionError, APITimeoutError, 
    APIRateLimitError, APIResponseError, ValidationError
)

# Type variables for better type hinting
T = TypeVar('T')
APIResponse = Optional[Union[Dict[str, Any], str]]
APIMethod = Callable[..., APIResponse]

logger = logging.getLogger(__name__)

def handle_errors(func: APIMethod) -> APIMethod:
    """Decorator to handle errors for API calls with comprehensive error categorization.
    
    This decorator provides enhanced error handling for API methods by:
    - Validating input parameters
    - Catching and categorizing different types of exceptions
    - Providing meaningful error messages
    - Logging errors for debugging purposes
    
    Args:
        func: The API method function to wrap with error handling.
        
    Returns:
        APIMethod: The wrapped function with comprehensive error handling.
        
    Note:
        This decorator automatically validates string parameters to ensure 
        they are not empty and handles various API-specific exceptions.
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> APIResponse:
        func_name = getattr(func, '__name__', 'unknown_function')
        
        try:
            # Input validation for common parameters
            if len(args) > 1:  # Has parameters beyond self
                for i, arg in enumerate(args[1:], 1):  # Skip self
                    if isinstance(arg, str) and not arg.strip():
                        raise ValidationError(f"Parameter {i} cannot be empty string")
            
            response = func(*args, **kwargs)
            
            # Additional response validation
            if response is None:
                logger.warning(f"{func_name}: Received None response")
                return None
                
            if isinstance(response, dict) and response.get("error"):
                error_msg = response.get("error", "Unknown API error")
                logger.error(f"{func_name}: API returned error - {error_msg}")
                raise APIResponseError(f"API error: {error_msg}")
                
            return response
            
        except ValidationError as e:
            logger.error(f"{func_name}: Validation error - {e.message}")
            return None
            
        except APITimeoutError as e:
            logger.error(f"{func_name}: Timeout error - {e.message}")
            return None
            
        except APIConnectionError as e:
            logger.error(f"{func_name}: Connection error - {e.message}")
            return None
            
        except APIRateLimitError as e:
            logger.warning(f"{func_name}: Rate limit error - {e.message}")
            return None
            
        except APIResponseError as e:
            logger.error(f"{func_name}: Response error - {e.message}")
            return None
            
        except PDDIKTIError as e:
            logger.error(f"{func_name}: PDDIKTI API error - {e.message}")
            return None
            
        except Exception as e:
            logger.error(f"{func_name}: Unexpected error - {str(e)}", exc_info=True)
            return None
            
    return wrapper

class api:
    def __init__(self) -> None:
        """Initialize the PDDIKTI API client.
        
        Creates a new instance of the PDDIKTI API client with all necessary
        components including the helper class for HTTP operations, API endpoint
        configuration, and logging setup.
        
        Raises:
            PDDIKTIError: If the API client initialization fails due to 
                         configuration issues or network problems.
                         
        Example:
            >>> api_client = api()
            >>> # or using context manager
            >>> with api() as client:
            ...     result = client.search_mahasiswa("John")
        """
        try:
            self.H: helper = helper()
            self.api_link: str = self.H.endpoint()
            self.logger: logging.Logger = logging.getLogger(__name__)
            
        except Exception as e:
            logger.error(f"Failed to initialize API client: {e}")
            raise PDDIKTIError(f"Initialization failed: {str(e)}")
    
    def __enter__(self) -> 'api':
        """Enter the context manager.
        
        Returns:
            api: The API client instance for use within the context.
        """
        return self
    
    def __exit__(self, 
                 exc_type: Optional[type], 
                 exc_val: Optional[BaseException], 
                 exc_tb: Optional[Any]) -> None:
        """Exit the context manager and perform cleanup.
        
        Args:
            exc_type: The exception type if an exception occurred.
            exc_val: The exception value if an exception occurred.
            exc_tb: The exception traceback if an exception occurred.
        """
        self.close()
        
        # Log any exceptions that occurred
        if exc_type is not None:
            self.logger.error(f"Exception in context: {exc_type.__name__}: {exc_val}")
    
    def close(self) -> None:
        """Close the API client and release resources.
        
        Properly closes the helper class and releases any network resources
        that were allocated during the API client's lifetime.
        
        Note:
            This method is automatically called when using the context manager,
            but can be called manually if needed.
        """
        try:
            if hasattr(self.H, 'close'):
                self.H.close()
                self.logger.debug("API client closed successfully")
        except Exception as e:
            self.logger.error(f"Error closing API client: {e}")
    
    def _validate_keyword(self, keyword: str, max_length: int = 100) -> None:
        """Validate search keyword parameters.
        
        Ensures that the provided keyword is a valid string that meets
        the requirements for API search operations.
        
        Args:
            keyword: The search keyword to validate.
            max_length: Maximum allowed length for the keyword. Defaults to 100.
            
        Raises:
            ValidationError: If the keyword is not a string, is empty, 
                           or exceeds the maximum length.
                           
        Example:
            >>> self._validate_keyword("John Doe")  # Valid
            >>> self._validate_keyword("")  # Raises ValidationError
        """
        if not isinstance(keyword, str):
            raise ValidationError("Keyword must be a string")
            
        if not keyword or not keyword.strip():
            raise ValidationError("Keyword cannot be empty")
            
        if len(keyword) > max_length:
            raise ValidationError(f"Keyword too long (max {max_length} characters)")
    
    def _validate_year(self, year: Union[int, str], field_name: str = "Year") -> None:
        """Validate year parameter for API calls.
        
        Ensures the year parameter is valid and within reasonable bounds.
        Accepts both integer and string representations of years.
        
        Args:
            year: The year to validate (accepts int or str).
            field_name: Name of the field for error messages. Defaults to "Year".
            
        Raises:
            ValidationError: If the year is None, empty, not a valid number,
                           or outside the range 1900-2100.
                           
        Example:
            >>> self._validate_year(2024)     # Valid
            >>> self._validate_year("2024")   # Valid  
            >>> self._validate_year(1800)     # Raises ValidationError
        """
        if year is None:
            raise ValidationError(f"{field_name} cannot be None")
        
        # Convert to string if it's an integer
        year_str = str(year)
        
        if not year_str.strip():
            raise ValidationError(f"{field_name} cannot be empty")
        
        # Basic year validation (should be reasonable year)
        try:
            year_int = int(year_str)
            if year_int < 1900 or year_int > 2100:
                raise ValidationError(f"{field_name} must be between 1900 and 2100")
        except ValueError:
            raise ValidationError(f"{field_name} must be a valid year number")
    
    def _validate_semester(self, semester: Union[int, str], field_name: str = "Semester") -> None:
        """Validate semester parameter for API calls.
        
        Ensures the semester parameter is valid for PDDIKTI API which expects
        format YYYYS where YYYY is year (1900-2100) and S is semester (1-2).
        
        Args:
            semester: The semester to validate in YYYYS format (accepts int or str).
            field_name: Name of the field for error messages. Defaults to "Semester".
            
        Raises:
            ValidationError: If the semester is None, empty, not a valid number,
                           wrong format, or year/semester out of range.
                           
        Example:
            >>> self._validate_semester(20241)     # Valid (year 2024, semester 1)
            >>> self._validate_semester("20242")   # Valid (year 2024, semester 2)  
            >>> self._validate_semester(18001)     # Raises ValidationError (year too old)
            >>> self._validate_semester(20243)     # Raises ValidationError (invalid semester)
        """
        if semester is None:
            raise ValidationError(f"{field_name} cannot be None")
        
        # Convert to string if it's an integer
        semester_str = str(semester)
        
        if not semester_str.strip():
            raise ValidationError(f"{field_name} cannot be empty")
        
        # Validate semester format (YYYYS - 5 digits)
        try:
            semester_int = int(semester_str)
            
            # Check if it's 5 digits
            if len(semester_str) != 5:
                raise ValidationError(f"{field_name} must be in YYYYS format (5 digits), e.g., 20241 or 20242")
            
            # Extract year and semester parts
            year = semester_int // 10  # First 4 digits
            sem = semester_int % 10    # Last digit
            
            # Validate year range
            if year < 1900 or year > 2100:
                raise ValidationError(f"Year in {field_name} must be between 1900 and 2100")
            
            # Validate semester (usually 1 or 2, but allow up to 9 for flexibility)
            if sem < 1 or sem > 2:
                raise ValidationError(f"Semester digit in {field_name} must be 1 or 2 (got {sem})")
                
        except ValueError:
            raise ValidationError(f"{field_name} must be a valid semester number in YYYYS format")
    
    def _validate_id(self, id_value: str, field_name: str = "ID") -> None:
        """Validate ID parameters for API calls.
        
        Ensures that ID parameters meet the basic format requirements for
        PDDIKTI API calls. IDs are typically base64-encoded strings.
        
        Args:
            id_value: The ID string to validate.
            field_name: Type of ID for error messages. Defaults to "ID".
            
        Raises:
            ValidationError: If the ID is not a string, is empty, or appears
                           to be too short (less than 10 characters).
                           
        Example:
            >>> self._validate_id("f1c3b0ea-c239-45dd-841f...")  # Valid
            >>> self._validate_id("123")  # Raises ValidationError (too short)
        """
        if not isinstance(id_value, str):
            raise ValidationError(f"{field_name} must be a string")
            
        if not id_value or not id_value.strip():
            raise ValidationError(f"{field_name} cannot be empty")
            
        # Basic format validation for base64-like IDs
        if len(id_value) < 10:
            raise ValidationError(f"{field_name} appears to be too short")
    
    def _build_endpoint(self, path: str, *args: Union[str, int]) -> str:
        """Build complete API endpoint URL with parameters.
        
        Constructs a properly formatted API endpoint URL by combining the base
        API link with the specified path and encoded parameters.
        
        Args:
            path: The API endpoint path (e.g., "pencarian/mhs").
            *args: Variable number of parameters to append to the URL.
                  Each parameter will be URL-encoded automatically.
                  
        Returns:
            str: Complete formatted API endpoint URL.
            
        Example:
            >>> self._build_endpoint("pencarian/mhs", "John Doe")
            'https://api.pddikti.kemdikbud.go.id/pencarian/mhs/John%20Doe'
        """
        if not path:
            raise ValidationError("API path cannot be empty")
            
        try:
            parsed_args: List[str] = [self.H.parse(arg) for arg in args if arg is not None]
            if parsed_args:
                full_path: str = f"{path}/{'/'.join(parsed_args)}"
            else:
                full_path = path
                
            endpoint: str = f"{self.api_link}/{full_path}"
            self.logger.debug(f"Built endpoint: {endpoint}")
            return endpoint
            
        except Exception as e:
            raise ValidationError(f"Error building endpoint: {str(e)}")

    # Search
    @handle_errors
    def search_all(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Search across all categories in the PDDIKTI database.
        
        Performs a comprehensive search across students (mahasiswa), lecturers (dosen),
        universities (perguruan tinggi), and study programs (program studi) using a
        single keyword.
        
        Args:
            keyword: The search term to query across all categories. Should be a
                    non-empty string with meaningful content.

        Returns:
            Optional[Dict[str, Any]]: A dictionary containing search results organized
                by category, or None if the search fails or no results are found.
                
        Raises:
            ValidationError: If the keyword is invalid (empty, too long, or wrong type).
            APIConnectionError: If there's a network connectivity issue.
            APITimeoutError: If the request times out.
            
        Example:
            >>> with api() as client:
            ...     results = client.search_all("Universitas Indonesia")
            ...     if results:
            ...         print(f"Found {len(results)} categories")

        Data Structure:
            Returns data in format:
            [
                'mahasiswa', 
                ['id', 'nama', 'nim', 'nama_pt', 'singkatan_pt', 'nama_prodi'], 
                'dosen', 
                ['id', 'nama', 'nidn', 'nama_pt', 'singkatan_pt', 'nama_prodi'], 
                'pt', 
                ['id', 'kode', 'nama_singkat', 'nama'], 
                'prodi', 
                ['id', 'nama', 'jenjang', 'pt', 'pt_singkat']
            ]
        
        Note:
            The API may return "sinkatan_pt" instead of "singkatan_pt" in some
            responses due to a typo in the original API endpoint.
        """
        self._validate_keyword(keyword)
        endpoint: str = self._build_endpoint("pencarian/all", keyword)
        return self.H.response(endpoint)

    @handle_errors
    def search_mahasiswa(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Search for students (mahasiswa) in the PDDIKTI database.
        
        Searches for student records matching the provided keyword. The search
        can match against student names and returns comprehensive information
        about each matching student.
        
        Args:
            keyword: The search term for student names. Should be a meaningful
                    search term (e.g., student's first name, last name, or full name).

        Returns:
            Optional[Dict[str, Any]]: A dictionary containing matching student records,
                or None if no students are found or the search fails.
                
        Raises:
            ValidationError: If the keyword is invalid (empty, too long, or wrong type).
            APIConnectionError: If there's a network connectivity issue.
            APITimeoutError: If the request times out.
            
        Example:
            >>> with api() as client:
            ...     students = client.search_mahasiswa("Ahmad")
            ...     for student in students.get('data', []):
            ...         print(f"Student: {student['nama']} - NIM: {student['nim']}")

        Data Structure:
            Each student record contains:
            ['id', 'nama', 'nim', 'nama_pt', 'singkatan_pt', 'nama_prodi']
            
            Where:
            - id: Unique student identifier
            - nama: Student's full name
            - nim: Student identification number (Nomor Induk Mahasiswa)
            - nama_pt: Full university name
            - singkatan_pt: University abbreviation
            - nama_prodi: Study program name
        """
        self._validate_keyword(keyword)
        endpoint: str = self._build_endpoint("pencarian/mhs", keyword)
        return self.H.response(endpoint)

