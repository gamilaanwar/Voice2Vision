"""
Parses uploaded transcript files into plain text. NOTE: this does not perform any
speech-to-text / audio transcription — it only extracts text from an ALREADY
transcribed document (txt, docx, pdf, json).
"""
import json
from io import BytesIO


class UnsupportedFileError(Exception):
    pass


def parse_transcript_file(filename: str, content: bytes) -> str:
    lower = filename.lower()

    if lower.endswith(".txt"):
        return content.decode("utf-8", errors="replace")

    if lower.endswith(".json"):
        data = json.loads(content.decode("utf-8", errors="replace"))
        # Accept either a raw string, or a list of {speaker, text} segments.
        if isinstance(data, str):
            return data
        if isinstance(data, list):
            lines = []
            for seg in data:
                speaker = seg.get("speaker") or seg.get("speaker_label") or ""
                text = seg.get("text", "")
                lines.append(f"{speaker}: {text}".strip(": ").strip())
            return "\n".join(lines)
        if isinstance(data, dict) and "transcript" in data:
            return str(data["transcript"])
        raise UnsupportedFileError("Unrecognized JSON transcript structure.")

    if lower.endswith(".docx"):
        try:
            import docx  # python-docx
        except ImportError as e:
            raise UnsupportedFileError(
                "python-docx is not installed on the server."
            ) from e
        document = docx.Document(BytesIO(content))
        return "\n".join(p.text for p in document.paragraphs if p.text.strip())

    if lower.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as e:
            raise UnsupportedFileError("pypdf is not installed on the server.") from e
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise UnsupportedFileError(
        f"Unsupported file type for '{filename}'. Supported: .txt, .docx, .pdf, .json"
    )


def split_into_segments(transcript: str):
    """
    Best-effort split of a plain "Speaker: text" transcript into (speaker, text) tuples,
    used only to populate TranscriptSegment rows for the evidence viewer. If a line does
    not match the "Speaker: text" pattern, speaker is None.
    """
    segments = []
    for raw_line in transcript.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if ":" in line:
            speaker, _, text = line.partition(":")
            speaker = speaker.strip()
            text = text.strip()
            if speaker and len(speaker.split()) <= 4 and text:
                segments.append((speaker, text))
                continue
        segments.append((None, line))
    return segments
