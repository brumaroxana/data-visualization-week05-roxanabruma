import json
import os
from typing import Any

import gradio as gr
import httpx


API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

conservation_statuses = [
    "Least Concern",
    "Near Threatened",
    "Vulnerable",
    "Endangered",
    "Critically Endangered",
    "Extinct in the Wild",
    "Extinct",
]

bird_families = [
    "Accipitridae",
    "Alcedinidae",
    "Alcidae",
    "Anatidae",
    "Ardeidae",
    "Corvidae",
    "Falconidae",
    "Fringillidae",
    "Laridae",
    "Paridae",
    "Passeridae",
    "Scolopacidae",
    "Strigidae",
    "Turdidae",
]


def _normalize_value(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=str, ensure_ascii=False)
    return value


def _records_to_table(records: list[dict[str, Any]]) -> tuple[list[list[Any]], list[str]]:
    if not records:
        return [], []

    columns: list[str] = []
    for record in records:
        for key in record.keys():
            if key not in columns:
                columns.append(key)

    rows = [[_normalize_value(record.get(column)) for column in columns] for record in records]
    return rows, columns


def _get_records(path: str) -> tuple[list[list[Any]], list[str], str]:
    url = f"{API_BASE_URL}{path}"
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url)
            response.raise_for_status()
            payload = response.json()

        if not isinstance(payload, list):
            return [], [], f"❌ Expected a list from {path}, got a different response."

        rows, columns = _records_to_table(payload)
        return rows, columns, f"✅ Loaded {len(rows)} rows from {path}."
    except httpx.HTTPStatusError as exc:
        return [], [], f"❌ HTTP {exc.response.status_code} while loading {path}: {exc.response.text}"
    except Exception as exc:
        return [], [], f"❌ Failed to load {path}: {exc}"


def load_species_table() -> tuple[dict[str, Any], str]:
    rows, columns, message = _get_records("/species/")
    return gr.update(value=rows, headers=columns), message


def load_birds_table() -> tuple[dict[str, Any], str]:
    rows, columns, message = _get_records("/birds/")
    return gr.update(value=rows, headers=columns), message


def load_birdspotting_table() -> tuple[dict[str, Any], str]:
    rows, columns, message = _get_records("/birdspotting/")
    return gr.update(value=rows, headers=columns), message


def get_species_choices() -> list[tuple[str, int]]:
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{API_BASE_URL}/species/")
            response.raise_for_status()
            payload = response.json()

        if not isinstance(payload, list):
            return []

        choices: list[tuple[str, int]] = []
        for species in payload:
            species_id = species.get("id")
            name = species.get("name", "Unknown")
            scientific_name = species.get("scientific_name", "")
            if species_id is None:
                continue
            label = f"{name} ({scientific_name})" if scientific_name else str(name)
            choices.append((label, int(species_id)))
        return choices
    except Exception:
        return []


def load_species_choices_for_birds() -> tuple[dict[str, Any], str]:
    choices = get_species_choices()
    if not choices:
        return gr.update(choices=[], value=None), "❌ Could not load species choices."
    return gr.update(choices=choices, value=choices[0][1]), f"✅ Loaded {len(choices)} species choices."


def get_bird_choices() -> list[tuple[str, int]]:
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{API_BASE_URL}/birds/")
            response.raise_for_status()
            payload = response.json()

        if not isinstance(payload, list):
            return []

        choices: list[tuple[str, int]] = []
        for bird in payload:
            bird_id = bird.get("id")
            nickname = bird.get("nickname", "Unknown")
            ring_code = bird.get("ring_code", "")
            if bird_id is None:
                continue
            label = f"{nickname} [{ring_code}]" if ring_code else str(nickname)
            choices.append((label, int(bird_id)))
        return choices
    except Exception:
        return []


def load_bird_choices_for_sightings() -> tuple[dict[str, Any], str]:
    choices = get_bird_choices()
    if not choices:
        return gr.update(choices=[], value=None), "❌ Could not load bird choices."
    return gr.update(choices=choices, value=choices[0][1]), f"✅ Loaded {len(choices)} bird choices."


def create_species(name: str, scientific_name: str, family: str, conservation_status: str, wingspan_cm: float):
    payload = {
        "name": name,
        "scientific_name": scientific_name,
        "family": family,
        "conservation_status": conservation_status,
        "wingspan_cm": wingspan_cm,
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(f"{API_BASE_URL}/species/", json=payload)
            response.raise_for_status()
        table_update, table_msg = load_species_table()
        return f"✅ Species created successfully. {table_msg}", table_update
    except httpx.HTTPStatusError as exc:
        return f"❌ Could not create species: {exc.response.text}", gr.update()
    except Exception as exc:
        return f"❌ Could not create species: {exc}", gr.update()


def create_bird(nickname: str, ring_code: str, age: float, species_id: int | None):
    if species_id is None:
        return "❌ Please select a species.", gr.update()

    payload = {
        "nickname": nickname,
        "ring_code": ring_code,
        "age": int(age),
        "species_id": int(species_id),
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(f"{API_BASE_URL}/birds/", json=payload)
            response.raise_for_status()
        table_update, table_msg = load_birds_table()
        return f"✅ Bird created successfully. {table_msg}", table_update
    except httpx.HTTPStatusError as exc:
        return f"❌ Could not create bird: {exc.response.text}", gr.update()
    except Exception as exc:
        return f"❌ Could not create bird: {exc}", gr.update()


def create_birdspotting(bird_id: int | None, spotted_at: str, location: str, observer_name: str, notes: str):
    if bird_id is None:
        return "❌ Please select a bird.", gr.update()

    payload = {
        "bird_id": int(bird_id),
        "spotted_at": spotted_at,
        "location": location,
        "observer_name": observer_name,
        "notes": notes or None,
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(f"{API_BASE_URL}/birdspotting/", json=payload)
            response.raise_for_status()
        table_update, table_msg = load_birdspotting_table()
        return f"✅ Birdspotting created successfully. {table_msg}", table_update
    except httpx.HTTPStatusError as exc:
        return f"❌ Could not create birdspotting: {exc.response.text}", gr.update()
    except Exception as exc:
        return f"❌ Could not create birdspotting: {exc}", gr.update()


with gr.Blocks(title="Bird API Integration") as demo:
    gr.Markdown("# Bird API Integration")
    gr.Markdown("## Explore and add data for Species, Birds, and Birdspotting using your FastAPI backend")

    with gr.Tab("Species"):
        species_status = gr.Markdown("Click refresh to load species data.")
        species_table = gr.DataFrame(label="Species", interactive=False)
        species_refresh = gr.Button("Refresh species")

        gr.Markdown("### Add species")
        species_name = gr.Textbox(label="Name")
        species_scientific_name = gr.Textbox(label="Scientific name")
        species_family = gr.Dropdown(
            choices=bird_families,
            label="Family",
            filterable=True,
            allow_custom_value=False,
        )
        species_conservation = gr.Dropdown(
            choices=conservation_statuses,
            label="Conservation status",
            value=conservation_statuses[0],
        )
        species_wingspan = gr.Slider(
            label="Wingspan (cm)",
            minimum=5,
            maximum=300,
            step=5,
            value=50,
        )
        species_submit = gr.Button("Create species")

    with gr.Tab("Birds"):
        birds_status = gr.Markdown("Click refresh to load birds data.")
        birds_table = gr.DataFrame(label="Birds", interactive=False)
        birds_refresh = gr.Button("Refresh birds")

        gr.Markdown("### Add bird")
        bird_nickname = gr.Textbox(label="Nickname")
        bird_ring_code = gr.Textbox(label="Ring code")
        bird_age = gr.Number(label="Age", minimum=0, precision=0)
        bird_species_id = gr.Dropdown(
            choices=get_species_choices(),
            label="Species",
            filterable=True,
            allow_custom_value=False,
        )
        birds_refresh_species = gr.Button("Refresh species list")
        birds_submit = gr.Button("Create bird")

    with gr.Tab("Birdspotting"):
        spot_status = gr.Markdown("Click refresh to load birdspotting data.")
        spot_table = gr.DataFrame(label="Birdspotting", interactive=False)
        spot_refresh = gr.Button("Refresh birdspotting")

        gr.Markdown("### Add birdspotting")
        spot_bird_id = gr.Dropdown(
            choices=get_bird_choices(),
            label="Bird",
            filterable=True,
            allow_custom_value=False,
        )
        spot_refresh_birds = gr.Button("Refresh bird list")
        spot_spotted_at = gr.Textbox(
            label="Spotted at (ISO datetime)",
            placeholder="2026-03-25T10:30:00",
        )
        spot_location = gr.Textbox(label="Location")
        spot_observer = gr.Textbox(label="Observer name")
        spot_notes = gr.Textbox(label="Notes")
        spot_submit = gr.Button("Create birdspotting")

    species_refresh.click(
        fn=load_species_table,
        inputs=[],
        outputs=[species_table, species_status],
    )

    demo.load(
        fn=load_species_table,
        inputs=[],
        outputs=[species_table, species_status],
    )
    demo.load(
        fn=load_birds_table,
        inputs=[],
        outputs=[birds_table, birds_status],
    )
    birds_refresh.click(
        fn=load_birds_table,
        inputs=[],
        outputs=[birds_table, birds_status],
    )
    birds_refresh_species.click(
        fn=load_species_choices_for_birds,
        inputs=[],
        outputs=[bird_species_id, birds_status],
    )
    spot_refresh.click(
        fn=load_birdspotting_table,
        inputs=[],
        outputs=[spot_table, spot_status],
    )
    spot_refresh_birds.click(
        fn=load_bird_choices_for_sightings,
        inputs=[],
        outputs=[spot_bird_id, spot_status],
    )

    demo.load(
        fn=load_birdspotting_table,
        inputs=[],
        outputs=[spot_table, spot_status],
    )

    demo.load(
        fn=load_bird_choices_for_sightings,
        inputs=[],
        outputs=[spot_bird_id, spot_status],
    )

    demo.load(
        fn=load_species_choices_for_birds,
        inputs=[],
        outputs=[bird_species_id, birds_status],
    )

    species_submit.click(
        fn=create_species,
        inputs=[
            species_name,
            species_scientific_name,
            species_family,
            species_conservation,
            species_wingspan,
        ],
        outputs=[species_status, species_table],
    )
    birds_submit.click(
        fn=create_bird,
        inputs=[bird_nickname, bird_ring_code, bird_age, bird_species_id],
        outputs=[birds_status, birds_table],
    )
    spot_submit.click(
        fn=create_birdspotting,
        inputs=[spot_bird_id, spot_spotted_at, spot_location, spot_observer, spot_notes],
        outputs=[spot_status, spot_table],
    )


if __name__ == "__main__":
    demo.launch()
