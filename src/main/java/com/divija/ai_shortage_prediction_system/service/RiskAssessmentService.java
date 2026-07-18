package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.RiskAssessment;
import com.divija.ai_shortage_prediction_system.repository.RiskAssessmentRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class RiskAssessmentService {

    @Autowired
    private RiskAssessmentRepository repository;

    public RiskAssessment saveRiskAssessment(RiskAssessment riskAssessment) {
        return repository.save(riskAssessment);
    }

    public List<RiskAssessment> getAllRiskAssessments() {
        return repository.findAll();
    }

    public Optional<RiskAssessment> getRiskAssessmentById(Long id) {
        return repository.findById(id);
    }

    public List<RiskAssessment> getRiskAssessmentsByRiskLevel(String riskLevel) {
        return repository.findByRiskLevel(riskLevel);
    }

    public void deleteRiskAssessment(Long id) {
        repository.deleteById(id);
    }
}