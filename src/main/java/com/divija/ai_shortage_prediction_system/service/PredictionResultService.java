package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.PredictionResult;
import com.divija.ai_shortage_prediction_system.repository.PredictionResultRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class PredictionResultService {

    @Autowired
    private PredictionResultRepository repository;

    public PredictionResult savePrediction(PredictionResult prediction) {
        return repository.save(prediction);
    }

    public List<PredictionResult> getAllPredictions() {
        return repository.findAll();
    }

    public Optional<PredictionResult> getPredictionById(Long id) {
        return repository.findById(id);
    }

    public List<PredictionResult> getPredictionsByRisk(String riskLevel) {
        return repository.findByRiskLevel(riskLevel);
    }

    public List<PredictionResult> getPredictionsByState(Long stateId) {
        return repository.findByStateId(stateId);
    }

    public List<PredictionResult> getPredictionsByCommodity(Long commodityId) {
        return repository.findByCommodityId(commodityId);
    }

    public void deletePrediction(Long id) {
        repository.deleteById(id);
    }
}