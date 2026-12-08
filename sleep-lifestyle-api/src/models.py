from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    version: str


class ValidationSettings(BaseModel):
    required_columns: list[str] = Field(default_factory=list)
    numeric_columns: list[str] = Field(default_factory=list)


class MissingSettings(BaseModel):
    enabled: bool = True
    axis: str = "rows"


class OutlierSettings(BaseModel):
    enabled: bool = False
    columns: list[str] = Field(default_factory=list)
    method: str = "iqr"
    threshold: float = 1.5


class ProcessingSettings(BaseModel):
    remove_duplicates: bool = True
    missing: MissingSettings = Field(default_factory=MissingSettings)
    outliers: OutlierSettings = Field(default_factory=OutlierSettings)


class ProcessConfig(BaseModel):
    validation: ValidationSettings = Field(default_factory=ValidationSettings)
    processing: ProcessingSettings = Field(default_factory=ProcessingSettings)


class SleepUploadInfo(BaseModel):
    filename: str
    rows: int
    columns: int
    column_names: list[str]


class SleepDataResponse(BaseModel):
    data: list[dict]
    total_rows: int


class SleepProcessingReport(BaseModel):
    validation_rows_removed: int
    cleaning_report: dict

class SleepStatsResponse(BaseModel):
    sleep_duration: float
    average_stress: float
    average_quality: float


class GroupAverages(BaseModel):
    avg_sleep_duration: float
    avg_sleep_quality: float
    avg_stress_level: float


class SleepProfileResponse(BaseModel):
    age_min: int
    age_max: int
    gender: str
    count: int
    group: GroupAverages | None = None
    overall: GroupAverages
    small_group: bool