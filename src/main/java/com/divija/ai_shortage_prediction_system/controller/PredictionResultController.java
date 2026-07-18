package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.PredictionResult;
import com.divija.ai_shortage_prediction_system.service.PredictionResultService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/predictions")
@CrossOrigin(origins = "*")
public class PredictionResultController {

    @Autowired
    private PredictionResultService service;

    @PostMapping
    public PredictionResult savePrediction(@RequestBody PredictionResult prediction) {
        return service.savePrediction(prediction);
    }

    @GetMapping
    public List<PredictionResult> getAllPredictions() {
        return service.getAllPredictions();
    }

    @GetMapping("/{id}")
    public Optional<PredictionResult> getPredictionById(@PathVariable Long id) {
        return service.getPredictionById(id);
    }

    @GetMapping("/risk/{riskLevel}")
    public List<PredictionResult> getPredictionsByRisk(@PathVariable String riskLevel) {
        return service.getPredictionsByRisk(riskLevel);
    }

    @GetMapping("/state/{stateId}")
    public List<PredictionResult> getPredictionsByState(@PathVariable Long stateId) {
        return service.getPredictionsByState(stateId);
    }

    @GetMapping("/commodity/{commodityId}")
    public List<PredictionResult> getPredictionsByCommodity(@PathVariable Long commodityId) {
        return service.getPredictionsByCommodity(commodityId);
    }

    @DeleteMapping("/{id}")
    public String deletePrediction(@PathVariable Long id) {
        service.deletePrediction(id);
        return "Prediction deleted successfully.";
    }
}