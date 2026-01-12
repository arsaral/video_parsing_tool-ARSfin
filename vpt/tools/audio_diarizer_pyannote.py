import os

from pyannote.audio import Pipeline
import torch

from vpt.models import DiarizationSegment, DiarizationOutput


class AudioDiarizer:
    def __init__(self):
        self._pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=os.environ.get("HUGGINGFACE_TOKEN"),
        )
                         
        try:
            self._pipeline.to(torch.device("cuda"))
        except:
            pass

        # Print available parameters
        print("Available pipeline parameters:")
        print(self._pipeline.parameters(instantiated=False))

        # Customize only valid parameters
        self._pipeline.instantiate({
            "clustering": {
                "threshold": 0.6,  # Example of a valid parameter 0.7  min_cluster_size 5
                "min_cluster_size": 3
            }
        })
        
    def print_parameters(self):
        """
        Print the current parameter values of the pyannote.audio pipeline.
        """
        parameters = self._pipeline.parameters()
        print("Current pipeline parameters:")
        for param, value in parameters.items():
            print(f"{param}: {value}")
         
        segmentation_params = self._pipeline.parameters()["segmentation"]
        print("\n\n\nSegmentation min_duration_off:", segmentation_params["min_duration_off"])
         
        print("********************************************")
        # Print all instantiated parameters
        print("Instantiated parameters:")
        print(self._pipeline.parameters(instantiated=True))

        # Access and print specific parameters
        clustering_params = self._pipeline.parameters(instantiated=True).get("clustering", {})
        threshold = clustering_params.get("threshold", "Not defined")
        print(f"Clustering threshold: {threshold}")
        """
        Current pipeline parameters:
        segmentation: {'min_duration_off': <pyannote.pipeline.parameter.Uniform object at 0x0000028775770C20>}
        clustering: {'threshold': <pyannote.pipeline.parameter.Uniform object at 0x00000287789D00B0>, 
                     'method': <pyannote.pipeline.parameter.Categorical object at 0x00000287789D15B0>, 
                     'min_cluster_size': <pyannote.pipeline.parameter.Integer object at 0x00000287789D27E0>}
        
        
        
        Segmentation min_duration_off: <pyannote.pipeline.parameter.Uniform object at 0x000001E596ADD880>
        ********************************************
        Instantiated parameters:
        {'segmentation': {'min_duration_off': 0.0}, 'clustering': {'method': 'centroid', 'min_cluster_size': 12, 'threshold': 0.7}}
        Clustering threshold: 0.7
        
        """
            
    def diarize(self, file_path: str) -> DiarizationOutput:
        diarization = self._pipeline(file_path)
        segs = [DiarizationSegment(seg.start, seg.end, sp) for seg, _, sp in diarization.itertracks(yield_label=True)]

        return DiarizationOutput(segs)
