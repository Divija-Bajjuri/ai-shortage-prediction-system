package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.Alert;
import com.divija.ai_shortage_prediction_system.repository.AlertRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class AlertService {

    @Autowired
    private AlertRepository repository;

    public Alert saveAlert(Alert alert) {
        return repository.save(alert);
    }

    public List<Alert> getAllAlerts() {
        return repository.findAll();
    }

    public Optional<Alert> getAlertById(Long id) {
        return repository.findById(id);
    }

    public List<Alert> getAlertsByStatus(String status) {
        return repository.findByStatus(status);
    }

    public List<Alert> getAlertsByType(String alertType) {
        return repository.findByAlertType(alertType);
    }

    public List<Alert> getAlertsByState(Long stateId) {
        return repository.findByStateId(stateId);
    }

    public void deleteAlert(Long id) {
        repository.deleteById(id);
    }
}