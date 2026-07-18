 package com.divija.ai_shortage_prediction_system.entity;

import jakarta.persistence.*;

import java.time.LocalDate;

@Entity
@Table(name = "risk_assessments")
public class RiskAssessment {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne
    @JoinColumn(name = "prediction_id")
    private PredictionResult predictionResult;

    private Double riskScore;

    private String riskLevel;

    @Column(length = 1000)
    private String recommendation;

    private LocalDate assessmentDate;

    public RiskAssessment() {
    }

    public Long getId() {
        return id;
    }

    public PredictionResult getPredictionResult() {
        return predictionResult;
    }

    public void setPredictionResult(PredictionResult predictionResult) {
        this.predictionResult = predictionResult;
    }

    public Double getRiskScore() {
        return riskScore;
    }

    public void setRiskScore(Double riskScore) {
        this.riskScore = riskScore;
    }

    public String getRiskLevel() {
        return riskLevel;
    }

    public void setRiskLevel(String riskLevel) {
        this.riskLevel = riskLevel;
    }

    public String getRecommendation() {
        return recommendation;
    }

    public void setRecommendation(String recommendation) {
        this.recommendation = recommendation;
    }

    public LocalDate getAssessmentDate() {
        return assessmentDate;
    }

    public void setAssessmentDate(LocalDate assessmentDate) {
        this.assessmentDate = assessmentDate;
    }
}