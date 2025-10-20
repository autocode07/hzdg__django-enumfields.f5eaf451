from django.utils.encoding import force_str

from rest_framework.fields import ChoiceField


class EnumField(ChoiceField):
    def __init__(self, enum, lenient=False, ints_as_names=False, **kwargs):
        """
        :param enum: The enumeration class.
        :param lenient: Whether to allow lenient parsing (case-insensitive, by value or name)
        :type lenient: bool
        :param ints_as_names: Whether to serialize integer-valued enums by their name, not the integer value
        :type ints_as_names: bool
        """
        self.enum = enum
        self.lenient = lenient
        self.ints_as_names = ints_as_names
        kwargs['choices'] = tuple((e.value, getattr(e, 'label', e.name)) for e in self.enum)
        super().__init__(**kwargs)

    def to_representation(self, instance):
        if instance in ('', None):
            return instance
        try:
            if not isinstance(instance, self.enum):
                instance = self.enum(instance)  # Try to cast it
            if self.ints_as_names and isinstance(instance.value, int):
                # If the enum value is an int, assume the name is more representative
                return instance.name.lower()
            return instance.value
        except ValueError:
            raise ValueError('Invalid value [{!r}] of enum {}'.format(instance, self.enum.__name__))

    def to_internal_value(self, data):
        """TODO: Implement this function"""
        if data in ('', None):
            return data
    
        if isinstance(data, self.enum):
            return data
    
        # Convert to string for consistent handling
        data_str = force_str(data)
    
        if self.lenient:
            # Try case-insensitive matching by name first
            for enum_member in self.enum:
                if enum_member.name.lower() == data_str.lower():
                    return enum_member
        
            # Try case-insensitive matching by value (if value is string)
            for enum_member in self.enum:
                if isinstance(enum_member.value, str) and enum_member.value.lower() == data_str.lower():
                    return enum_member
    
        # Try direct enum construction (by value)
        try:
            return self.enum(data)
        except (ValueError, TypeError):
            pass
    
        # Try by name (exact case)
        try:
            return self.enum[data_str]
        except KeyError:
            pass
    
        # If lenient mode, try by name with original data type
        if self.lenient:
            try:
                return self.enum[str(data)]
            except KeyError:
                pass
    
        self.fail('invalid_choice', input=data)
