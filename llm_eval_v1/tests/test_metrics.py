from benchmark_data import load_samples
from evaluator import STRATEGIES, run
from metrics import abstained, final_answer, has_facts, is_correct
from report import summarize


def test_facts_match_whole_words_only():
    assert has_facts("It costs 14 dollars.", [["14"]])
    assert not has_facts("It costs 140 dollars.", [["14"]])
    assert has_facts("299,792,458 m/s", [["299792458"]])


def test_abstention():
    assert abstained("Not found in context.")
    assert is_correct("I don\u2019t know", [], answerable=False)
    assert not is_correct("About 5 million.", [], answerable=False)


def test_final_answer():
    assert final_answer("Step 1...\nFinal answer: Canberra") == "Canberra"


def test_dataset_size():
    assert len(load_samples()) == 298
    assert load_samples() == load_samples()
    assert len({s["question"] for s in load_samples()}) == 298


def test_pipeline_with_fake_model_and_errors():
    def fake(model, prompt, seed=0):
        return "Not found in context"
    rows = run(load_samples(), ["fake"], generate=fake)
    assert len(rows) == 298 * len(STRATEGIES)
    assert summarize(rows, "unanswerable")["accuracy"].eq(1).all()

    def broken(model, prompt, seed=0):
        raise ConnectionError("down")
    assert summarize(run(load_samples(), ["fake"], generate=broken)).empty
