from collections import UserDict
from datetime import datetime, timedelta
from typing import Optional
import calendar
import pickle


class Field:
    def __init__(self, value) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    def __init__(self, value: str) -> None:
        if not isinstance(value, str) or len(value.strip()) == 0:
              raise ValueError("Name should be a text")
        super().__init__(value)


class Phone(Field):
    def __init__(self, value: str) -> None:
        if not (value.isdigit() and len(value) == 10):
              raise ValueError("Telephone must contain 10 digits")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value: str) -> None:
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        

        def __str__(self):
            return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    
    def add_phone(self, value: str) -> None:
         self.phones.append(Phone(value))


    def edit_phone(self, old_number: str, new_number: str) -> None:
         found = False

         for i, phone in enumerate(self.phones):
            if phone.value == old_number:
                self.phones[i] = Phone(new_number)
                found = True
                break
        
            if not found:
                raise ValueError(f"Phone number {old_number} not found")

    
    def remove_phone(self, number: str) -> None:
        for phone in self.phones:
            if phone.value == number:
                self.phones.remove(phone)
                return


    def find_phone(self, number: str) -> Optional[Phone]:
        for phone in self.phones:
            if phone.value == number:
                return phone
            
        return None        
         

    def add_birthday(self, birthday: str) -> None:
        self.birthday = Birthday(birthday)


    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"


class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        if not isinstance(record, Record):
            raise TypeError("record should be a Record type")
        
        self.data[record.name.value] = record

    
    def find(self, name: str) -> Optional[Record]:
        return self.data.get(name)
    

    def delete(self, name: str) -> None:
        self.data.pop(name, None)


    def get_birthday_for_year(self, birthday, target_year: int):
        if birthday.month == 2 and birthday.day == 29 and not calendar.isleap(target_year):
            return birthday.replace(year=target_year, month=3, day=1)
        
        return birthday.replace(year=target_year)


    def get_upcoming_birthdays(self) -> list[dict]:
        upcoming_birthdays = []
        today = datetime.today().date()

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday = record.birthday.value 
            birthday_this_year = self.get_birthday_for_year(birthday, today.year)

            if birthday_this_year < today:
                birthday_this_year = self.get_birthday_for_year(birthday, today.year + 1)

            difference_days = (birthday_this_year - today).days

            if 0 <= difference_days <= 7:
                day_of_week = birthday_this_year.weekday()

                if day_of_week == 5:
                    congratulation_date = birthday_this_year + timedelta(days=2)
                elif day_of_week == 6:
                    congratulation_date = birthday_this_year + timedelta(days=1)
                else:
                    congratulation_date = birthday_this_year

                congratulation_date_string = congratulation_date.strftime("%d.%m.%Y")
                upcoming_birthdays.append({
                    "name": record.name.value, 
                    "congratulation_date": congratulation_date_string
                })

        return upcoming_birthdays


def parse_input(user_input: str) -> tuple[str, list[str]]:
    input_parts = user_input.strip().split()

    if not input_parts:
        return "", []
    
    cmd = input_parts[0].strip().lower()
    args = input_parts[1:]
    return cmd, args


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Enter user name and the required information."
        except KeyError:
            return "Contact not found."
    
    return inner


def save_data(book: AddressBook, filename="addressbook.pkl") -> None:
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename="addressbook.pkl") -> AddressBook:
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


@input_error
def add_contact(args, book: AddressBook) -> str:
    name, phone, *_ = args
    record = book.find(name)
    
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = F"Contact {name} added"
    else:
        message = f"Contact {name} updated"

    if phone:
        record.add_phone(phone)

    return message


@input_error
def change_contact(args, book: AddressBook) -> str:
    name, old_phone, new_phone, *_ = args
    record = book.find(name)

    if record is None:
        message = f"Contact {name} is not found. Please create a record."
    else:
        record.edit_phone(old_phone, new_phone)
        message = f"Contact {name} updated"
    
    return message


@input_error
def show_phone(args, book: AddressBook) -> str:
    name, *_ = args
    record = book.find(name)

    if record is None:
        message = f"Contact {name} is not found. Please create a record."

    return str(record)


@input_error
def all(book: AddressBook) -> str:
    if not book.data:
        return "Address Book is empty. Create a record"
    
    result = []

    for record in book.values():
        result.append(str(record))

    return "\n".join(result)


@input_error
def add_birthday(args, book: AddressBook) -> str:
    name, birthday, *_ = args
    record = book.find(name)

    if record is None:
        return f"Contact {name} is not found. Please create a record"
    
    record.add_birthday(birthday)
    return f"Birthday added to contact {name}"


@input_error
def show_birthday(args, book: AddressBook) -> str:
    name, *_ = args
    record = book.find(name)

    if record is None:
        return f"Contact {name} is not found. Please create a record"
    
    if record.birthday is None:
        return f"Birthday for contact {name} was not set"
    
    return f"Birthday for contact {name} is {record.birthday}"


@input_error
def birthdays(book: AddressBook) -> str:
    birthdays_next_week = book.get_upcoming_birthdays()

    if len(birthdays_next_week) == 0:
        return f"There are no birthdays next week"
    
    result = [f"{user['name']}: {user['congratulation_date']}" for user in birthdays_next_week]
    return "\n".join(result)


def main():
    book = load_data()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)
        result = None

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            result = add_contact(args, book)

        elif command == "change":
            result = change_contact(args, book)

        elif command == "phone":
            result = show_phone(args, book)

        elif command == "all":
            result = all(book)

        elif command == "add-birthday":
            result = add_birthday(args, book)

        elif command == "show-birthday":
            result = show_birthday(args, book)

        elif command == "birthdays":
            result = birthdays(book)

        else:
            print("Invalid command.")

        if result:
            print(result)
        
        save_data(book)


if __name__ == "__main__":
    main()
