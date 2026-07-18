package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.PredictionResult;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface PredictionResultRepository extends JpaRepository<PredictionResult, Long> {

    List<PredictionResult> findByRiskLevel(String riskLevel);

    List<PredictionResult> findByStateId(Long stateId);

    List<PredictionResult> findByCommodityId(Long commodityId);

}
