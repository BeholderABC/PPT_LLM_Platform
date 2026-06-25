from core.input_processor import InputProcessor

processor = InputProcessor()

def test_text():
    result = processor.process(
        "../data/test.txt"
    )
    print(result)


if __name__ == "__main__":
    test_text()