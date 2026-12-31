from tempfile import NamedTemporaryFile
import csv
from collections.abc import Iterator
from pathlib import Path

from .models import Transaction


class TransactionRepository:
    FIELDNAMES = [
        "id",
        "type",
        "date",
        "amount",
        "category",
        "memo",
        "tags",
    ]

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.file_path = self.data_dir / "transactions.csv"

        self.data_dir.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            with self.file_path.open(
                "x", encoding="utf-8", newline=""
            ) as file:
                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()


    def add(self, transaction: Transaction) -> None:
        if self.find_by_id(transaction.id) is not None:
            raise ValueError(f"Duplicate transaction ID: {transaction.id}")
        with self.file_path.open(
            "a", encoding="utf-8", newline=""
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=self.FIELDNAMES
            )

            writer.writerow({
                "id": transaction.id,
                "type": transaction.type,
                "date": transaction.date,
                "amount": transaction.amount,
                "category": transaction.category,
                "memo": transaction.memo,
                "tags": ",".join(transaction.tags),
            })

    def iter_transactions(self) -> Iterator[Transaction]:
        with self.file_path.open(
            "r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                yield Transaction(
                    id=row["id"],
                    type=row["type"],
                    date=row["date"],
                    amount=int(row["amount"]),
                    category=row["category"],
                    memo=row["memo"],
                    tags=row["tags"].split(",")
                    if row["tags"] else [],
                )

    def update(self, transaction: Transaction) -> None:
        temp_path = None
        found = False

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=self.data_dir,
                delete=False,
            ) as file:
                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()

                for current in self.iter_transactions():
                    if current.id == transaction.id:
                        current = transaction
                        found = True

                    writer.writerow({
                        "id": current.id,
                        "type": current.type,
                        "date": current.date,
                        "amount": current.amount,
                        "category": current.category,
                        "memo": current.memo,
                        "tags": ",".join(current.tags),
                    })

            if not found:
                raise ValueError(
                    f"Transaction not found: {transaction.id}"
                )

            temp_path.replace(self.file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)



    def find_by_id(
        self, transaction_id: str
    ) -> Transaction | None:
        for transaction in self.iter_transactions():
            if transaction.id == transaction_id:
                return transaction

        return None


    def delete(self, transaction_id: str) -> None:
        temp_path = None
        found = False

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=self.data_dir,
                delete=False,
            ) as file:
                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()

                for current in self.iter_transactions():
                    if current.id == transaction_id:
                        found = True
                        continue

                    writer.writerow({
                        "id": current.id,
                        "type": current.type,
                        "date": current.date,
                        "amount": current.amount,
                        "category": current.category,
                        "memo": current.memo,
                        "tags": ",".join(current.tags),
                    })

            if not found:
                raise ValueError(
                    f"Transaction not found: {transaction_id}"
                )

            temp_path.replace(self.file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)



class CategoryRepository:
    FIELDNAMES = ["name"]

    DEFAULT_CATEGORIES = (
        "food",
        "transport",
        "shopping",
        "coffee",
        "education",
        "salary",
        "allowance",
        "other",
    )

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.file_path = self.data_dir / "categories.csv"

        self.data_dir.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            with self.file_path.open(
                "x", encoding="utf-8", newline=""
            ) as file:
                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()

                for name in self.DEFAULT_CATEGORIES:
                    writer.writerow({"name": name})


    def list_categories(self) -> list[str]:
        with self.file_path.open(
            "r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)

            return [row["name"] for row in reader]

    def exists(self, name: str) -> bool:
        return name in self.list_categories()


    def add(self, name: str) -> None:
        name = name.strip()

        if not name:
            raise ValueError(
                "Category name cannot be empty."
            )

        if self.exists(name):
            raise ValueError(
                f"Category already exists: {name}"
            )

        with self.file_path.open(
            "a", encoding="utf-8", newline=""
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=self.FIELDNAMES
            )

            writer.writerow({"name": name})


    def remove(self, name: str) -> None:
        name = name.strip()

        if not self.exists(name):
            raise ValueError(
                f"Category not found: {name}"
            )

        transactions = TransactionRepository(
            self.data_dir
        )

        for transaction in transactions.iter_transactions():
            if transaction.category == name:
                raise ValueError(
                    f"Category is in use: {name}"
                )

        names = self.list_categories()
        temp_path = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=self.data_dir,
                delete=False,
            ) as file:
                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()

                for category in names:
                    if category != name:
                        writer.writerow({"name": category})

            temp_path.replace(self.file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)



class BudgetRepository:
    FIELDNAMES = ["month", "amount"]

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.file_path = self.data_dir / "budgets.csv"

        self.data_dir.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            with self.file_path.open(
                "x", encoding="utf-8", newline=""
            ) as file:
                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()


    def get_budget(self, month: str) -> int | None:
        with self.file_path.open(
            "r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row["month"] == month:
                    return int(row["amount"])

        return None


    def set_budget(self, month: str, amount: int) -> None:
        budgets: dict[str, int] = {}

        with self.file_path.open(
            "r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                budgets[row["month"]] = int(row["amount"])

        budgets[month] = amount

        temp_path = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=self.data_dir,
                delete=False,
            ) as file:
                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file, fieldnames=self.FIELDNAMES
                )
                writer.writeheader()

                for saved_month, saved_amount in sorted(
                    budgets.items()
                ):
                    writer.writerow({
                        "month": saved_month,
                        "amount": saved_amount,
                    })

            temp_path.replace(self.file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
