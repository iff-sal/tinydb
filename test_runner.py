import subprocess
import unittest
import os

def run_script(commands):
    proc = subprocess.run(
        ["./tinydb", "test.db"],
        input="\n".join(commands) + "\n",
        text=True,
        capture_output=True,
    )
    return proc.stdout.splitlines()


class TestDatabase(unittest.TestCase):

    def setUp(self):
        if (os.path.exists("test.db")):
            os.remove("test.db")

    def tearDown(self):
        if (os.path.exists("test.db")):
                    os.remove("test.db")

    def test_inserts_and_retrieves_a_row(self):
        result = run_script([
            "insert 1 user1 person1@example.com",
            "select",
            ".exit",
        ])
        self.assertEqual(result, [
            "db > Executed.",
            "db > (1, user1, person1@example.com)",
            "Executed.",
            "db > ",
        ])

    def test_prints_error_message_when_table_is_full(self):
        script = []
        for i in range(1, 1402):
            script.append(f"insert {i} user{i} person{i}@example.com")
        script.append(".exit")
        result = run_script(script)
        self.assertEqual(result[-2:], [
            "db > Executed.",
            "db > Tried to fetch page number is out of bounds. 101 > 100",
        ])


    def test_allows_inserting_strings_that_are_the_maximum_length(self):
        long_username = "a"*32
        long_email = "a"*255
        script = [
            (f"insert 1 {long_username} {long_email}"),
            "select",
            ".exit"
        ]
        result = run_script(script)
        self.assertEqual(result, [
              "db > Executed.",
            (f"db > (1, {long_username}, {long_email})"),
              "Executed.",
              "db > ",
        ])

    def test_prints_error_message_if_strings_are_too_long(self):
        long_username = "a"*33
        long_email = "a"*256
        script = [
            (f"insert 1 {long_username} {long_email}"),
              "select",
              ".exit"
        ]
        result = run_script(script)
        self.assertEqual(result, [
              "db > String is too long.",
            (f"db > Executed."),
              "db > ",
        ])

    def test_prints_an_error_message_if_id_is_negative(self):
        script = [
            (f"insert -1 user1 person1@example.com"),
              "select",
              ".exit"
        ]
        result = run_script(script)
        self.assertEqual(result, [
              "db > ID must be positive.",
            (f"db > Executed."),
              "db > ",
        ])

    def test_keeps_data_after_closing_connection(self):
        script1 = [
            "insert 1 user1 person1@example.com",
            ".exit"
        ]
        result1 = run_script(script1)
        self.assertEqual(result1, [
            "db > Executed.",
            "db > "
        ])

        script2 = [
            "select",
            ".exit"
        ]
        result2 = run_script(script2)
        self.assertEqual(result2, [
            "db > (1, user1, person1@example.com)",
            "Executed.",
            "db > "
        ])

    def test_allows_printing_out_the_structure_of_a_one_node_btree(self):
        script = [
            f"insert {i} user{i} person{i}@example.com"
            for i in [3, 1, 2]
        ]
        script.append(".btree")
        script.append(".exit")
        result = run_script(script)

        self.assertEqual(result, [
            "db > Executed.",
            "db > Executed.",
            "db > Executed.",
            "db > Tree:",
            "- leaf (size 3)",
            "  - 1",
            "  - 2",
            "  - 3",
            "db > ",
        ])

    def test_prints_constants(self):
        script = [
            ".constants",
            ".exit",
        ]
        result = run_script(script)

        self.assertEqual(result, [
            "db > Constants:",
            "ROW_SIZE: 293",
            "COMMON_NODE_HEADER_SIZE: 6",
            "LEAF_NODE_HEADER_SIZE: 14",
            "LEAF_NODE_CELL_SIZE: 297",
            "LEAF_NODE_SPACE_FOR_CELLS: 4082",
            "LEAF_NODE_MAX_CELLS: 13",
            "db > ",
        ])    

    def test_prints_error_message_if_there_is_a_duplicate_id(self):
        script = [
            "insert 1 user1 person1@example.com",
            "insert 1 user1 person1@example.com",
            "select",
            ".exit",
        ]
        result = run_script(script)

        self.assertEqual(result, [
            "db > Executed.",
            "db > Error: Duplicate key.",
            "db > (1, user1, person1@example.com)",
            "Executed.",
            "db > ",
        ])

    def test_allows_printing_out_the_structure_of_a_3_leaf_node_btree(self):
        script = [
            f"insert {i} user{i} person{i}@example.com"
            for i in range(1, 15)
        ]
        script.append(".btree")
        script.append("insert 15 user15 person15@example.com")
        script.append(".exit")
        result = run_script(script)

        self.assertEqual(result[14:], [
            "db > Tree:",
            "- internal (size 1)",
            "  - leaf (size 7)",
            "    - 1",
            "    - 2",
            "    - 3",
            "    - 4",
            "    - 5",
            "    - 6",
            "    - 7",
            "  - key 7",
            "  - leaf (size 7)",
            "    - 8",
            "    - 9",
            "    - 10",
            "    - 11",
            "    - 12",
            "    - 13",
            "    - 14",
            "db > Executed.",
            "db > ",
        ])

    def test_prints_all_rows_in_a_multi_level_tree(self):
        script = [
            f"insert {i} user{i} person{i}@example.com"
            for i in range(1, 16)
        ]
        script.append("select")
        script.append(".exit")
        result = run_script(script)

        expected = ["db > (1, user1, person1@example.com)"] + [
            f"({i}, user{i}, person{i}@example.com)" for i in range(2, 16)
        ] + ["Executed.", "db > "]
        self.assertEqual(result[15:], expected)

    def test_allows_printing_out_the_structure_of_a_4_leaf_node_btree(self):
        ids = [
            18, 7, 10, 29, 23, 4, 14, 30, 15, 26,
            22, 19, 2, 1, 21, 11, 6, 20, 5, 8,
            9, 3, 12, 27, 17, 16, 13, 24, 25, 28,
        ]
        script = [f"insert {i} user{i} person{i}@example.com" for i in ids]
        script.append(".btree")
        script.append(".exit")
        result = run_script(script)

        self.assertEqual(result[30:], [
            "db > Tree:",
            "- internal (size 3)",
            "  - leaf (size 7)",
            "    - 1",
            "    - 2",
            "    - 3",
            "    - 4",
            "    - 5",
            "    - 6",
            "    - 7",
            "  - key 7",
            "  - leaf (size 8)",
            "    - 8",
            "    - 9",
            "    - 10",
            "    - 11",
            "    - 12",
            "    - 13",
            "    - 14",
            "    - 15",
            "  - key 15",
            "  - leaf (size 7)",
            "    - 16",
            "    - 17",
            "    - 18",
            "    - 19",
            "    - 20",
            "    - 21",
            "    - 22",
            "  - key 22",
            "  - leaf (size 8)",
            "    - 23",
            "    - 24",
            "    - 25",
            "    - 26",
            "    - 27",
            "    - 28",
            "    - 29",
            "    - 30",
            "db > ",
        ])

    def test_allows_printing_out_the_structure_of_a_7_leaf_node_btree(self):
        ids = [
            58, 56, 8, 54, 77, 7, 25, 71, 13, 22, 53, 51, 59, 32, 36, 79,
            10, 33, 20, 4, 35, 76, 49, 24, 70, 48, 39, 15, 47, 30, 86, 31,
            68, 37, 66, 63, 40, 78, 19, 46, 14, 81, 72, 6, 50, 85, 67, 2,
            55, 69, 5, 65, 52, 1, 29, 9, 43, 75, 21, 82, 12, 18, 60, 44,
        ]
        script = [f"insert {i} user{i} person{i}@example.com" for i in ids]
        script.append(".btree")
        script.append(".exit")
        result = run_script(script)

        self.assertEqual(result[64:], [
            "db > Tree:",
            "- internal (size 1)",
            "  - internal (size 2)",
            "    - leaf (size 7)",
            "      - 1",
            "      - 2",
            "      - 4",
            "      - 5",
            "      - 6",
            "      - 7",
            "      - 8",
            "    - key 8",
            "    - leaf (size 11)",
            "      - 9",
            "      - 10",
            "      - 12",
            "      - 13",
            "      - 14",
            "      - 15",
            "      - 18",
            "      - 19",
            "      - 20",
            "      - 21",
            "      - 22",
            "    - key 22",
            "    - leaf (size 8)",
            "      - 24",
            "      - 25",
            "      - 29",
            "      - 30",
            "      - 31",
            "      - 32",
            "      - 33",
            "      - 35",
            "  - key 35",
            "  - internal (size 3)",
            "    - leaf (size 12)",
            "      - 36",
            "      - 37",
            "      - 39",
            "      - 40",
            "      - 43",
            "      - 44",
            "      - 46",
            "      - 47",
            "      - 48",
            "      - 49",
            "      - 50",
            "      - 51",
            "    - key 51",
            "    - leaf (size 11)",
            "      - 52",
            "      - 53",
            "      - 54",
            "      - 55",
            "      - 56",
            "      - 58",
            "      - 59",
            "      - 60",
            "      - 63",
            "      - 65",
            "      - 66",
            "    - key 66",
            "    - leaf (size 7)",
            "      - 67",
            "      - 68",
            "      - 69",
            "      - 70",
            "      - 71",
            "      - 72",
            "      - 75",
            "    - key 75",
            "    - leaf (size 8)",
            "      - 76",
            "      - 77",
            "      - 78",
            "      - 79",
            "      - 81",
            "      - 82",
            "      - 85",
            "      - 86",
            "db > ",
        ])



if __name__ == "__main__":
    unittest.main()