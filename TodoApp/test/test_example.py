import pytest

def test_equal_or_not_equal():
    assert 1 == 1
    assert 2 != 3


def test_is_instance():
    assert isinstance("hello", str)
    assert not isinstance(123, str)

def test_boolean_checks():
    validate = True
    assert validate is True
    assert not (validate is False)
    assert ('hello' == 'world') is False


def test_type():
    assert isinstance(42, int)
    assert not isinstance(42.0, int)
    assert isinstance("test", str)
    assert not isinstance(None, str)
    
def test_greater_and_less_than():
    assert 5 > 3
    assert not (2 < 1)
    assert 10 >= 10
    assert not (8 <= 7)
    assert 3 < 5
def test_list_operations():
    my_list = [1, 2, 3]
    assert len(my_list) == 3
    assert 2 in my_list
    assert not (4 in my_list)
    my_list.append(4)
    assert my_list[-1] == 4
    my_list.remove(1)
    assert 1 not in my_list


class Student:
    def __init__(self, first_name, last_name, major):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major


@pytest.fixture
def default_student():
    return Student("John", "Doe", "Mathematics")


def test_student_class(default_student):
    assert default_student.first_name == "John"
    assert default_student.last_name == "Doe"
    assert default_student.major != "Computer Science"
    assert  (default_student.major == "Mathematics")
