package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.RiskAssessment;
import com.divija.ai_shortage_prediction_system.service.RiskAssessmentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/risk-assessments")
@CrossOrigin(origins = "*")
public class RiskAssessmentController {

    @Autowired
    private RiskAssessmentService service;

    @PostMapping
    public RiskAssessment saveRiskAssessment(@RequestBody RiskAssessment riskAssessment) {
        return service.saveRiskAssessment(riskAssessment);
    }

    @GetMapping
    public List<RiskAssessment> getAllRiskAssessments() {
        return service.getAllRiskAssessments();
    }

    @GetMapping("/{id}")
    public Optional<RiskAssessment> getRiskAssessmentById(@PathVariable Long id) {
        return service.getRiskAssessmentById(id);
    }

    @GetMapping("/risk/{riskLevel}")
    public List<RiskAssessment> getRiskAssessmentsByRiskLevel(@PathVariable String riskLevel) {
        return service.getRiskAssessmentsByRiskLevel(riskLevel);
    }

    @DeleteMapping("/{id}")
    public String deleteRiskAssessment(@PathVariable Long id) {
        service.deleteRiskAssessment(id);
        return "Risk Assessment deleted successfully.";
    }
}