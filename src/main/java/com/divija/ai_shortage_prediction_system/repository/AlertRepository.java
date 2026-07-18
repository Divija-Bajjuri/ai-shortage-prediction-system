package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.Alert;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface AlertRepository extends JpaRepository<Alert, Long> {

    List<Alert> findByStatus(String status);

    List<Alert> findByAlertType(String alertType);

    List<Alert> findByStateId(Long stateId);
}