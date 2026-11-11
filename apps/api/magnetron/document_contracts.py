from typing import Literal
from pydantic import Field,StrictBool,field_validator,model_validator
from .context_contracts import Confirmed,DocumentInput
from .execution_contracts import ExecutionContract
from .science_contracts import Identifier,Sha256


class DocumentUpload(DocumentInput):
    text: Literal['']= ''
    filename: str=Field(min_length=3,max_length=120)
    format: Literal['pdf','docx','text','markdown','html','csv','jsonl']
    data_base64: str=Field(min_length=4,max_length=5_333_336)
    @field_validator('filename')
    @classmethod
    def safe_filename(cls,value):
        if any(c in value for c in '/\\:\x00') or any(ord(c)<32 for c in value):raise ValueError('Use a plain filename')
        return value


class DocumentAction(ExecutionContract):
    expected_revision: int=Field(ge=1,strict=True)


class TranscriptPage(ExecutionContract):
    page: int=Field(ge=1,le=40,strict=True)
    disposition: Literal['transcribed','blank']='transcribed'
    text: str=Field(default='',max_length=20000)
    @model_validator(mode='after')
    def exact_disposition(self):
        if (self.disposition=='blank' and self.text) or (self.disposition=='transcribed' and len(self.text)<10):raise ValueError('Use reviewed blank without text, or a transcript of at least ten characters')
        return self


class DocumentTranscript(DocumentAction):
    original_digest: Sha256
    pages: tuple[TranscriptPage,...]=Field(min_length=1,max_length=40,strict=False)
    method: Literal['owner_transcription','externally_obtained_ocr']
    provenance: str=Field(min_length=20,max_length=1000)
    confirm_original_review: StrictBool
    @model_validator(mode='after')
    def explicit(self):
        if not self.confirm_original_review or len({p.page for p in self.pages})!=len(self.pages):raise ValueError('Review the original and provide unique page-bound transcripts')
        return self
