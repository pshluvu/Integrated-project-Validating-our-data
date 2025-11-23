import re
import pandas as pd
import logging
from data_ingestion import read_from_web_CSV

class WeatherDataProcessor:
    def __init__(self, config_params, logging_level="INFO"):
        # Configuration parameters
        self.weather_station_data = config_params['weather_csv_path']
        self.patterns = config_params['regex_patterns']
        self.weather_df = None
        self.initialize_logging(logging_level)

    def initialize_logging(self, logging_level):
        logger_name = __name__ + ".WeatherDataProcessor"
        self.logger = logging.getLogger(logger_name)
        self.logger.propagate = False

        if logging_level.upper() == "DEBUG":
            log_level = logging.DEBUG
        elif logging_level.upper() == "INFO":
            log_level = logging.INFO
        elif logging_level.upper() == "NONE":
            self.logger.disabled = True
            return
        else:
            log_level = logging.INFO

        self.logger.setLevel(log_level)

        if not self.logger.handlers:
            ch = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def weather_station_mapping(self):
        """Load weather station data from CSV."""
        self.weather_df = read_from_web_CSV(self.weather_station_data)
        self.logger.info("Successfully loaded weather station data from the web.")
        return self.weather_df

    def extract_measurement(self, message):
        """Extract measurement type and value from a message using regex patterns."""
        for key, pattern in self.patterns.items():
            match = re.search(pattern, message)
            if match:
                values = [x for x in match.groups() if x is not None]
                if values:
                    self.logger.debug(f"Measurement extracted: {key}")
                    return key, float(values[0])
        self.logger.debug("No measurement match found.")
        return None, None

    def process_messages(self):
        """Apply regex extraction to all messages in the DataFrame."""
        if self.weather_df is not None and 'Message' in self.weather_df.columns:
            result = self.weather_df['Message'].apply(self.extract_measurement)
            self.weather_df['Measurement'], self.weather_df['Value'] = zip(*result)
            self.logger.info("Messages processed and measurements extracted.")
        else:
            self.logger.warning("weather_df is not initialized or missing 'Message' column.")
        return self.weather_df

    def calculate_means(self):
        """Calculate mean values grouped by station and measurement."""
        if self.weather_df is not None:
            means = self.weather_df.groupby(by=['Weather_station_ID', 'Measurement'])['Value'].mean()
            self.logger.info("Mean values calculated.")
            return means.unstack()
        else:
            self.logger.warning("weather_df is not initialized, cannot calculate means.")
            return None

    def process(self):
        """Run the full weather data processing pipeline."""
        self.weather_station_mapping()
        self.process_messages()
        self.logger.info("Data processing completed.")
        return self.weather_df