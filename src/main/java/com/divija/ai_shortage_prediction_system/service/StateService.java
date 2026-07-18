package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.State;
import com.divija.ai_shortage_prediction_system.repository.StateRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class StateService {

    @Autowired
    private StateRepository stateRepository;

    public State addState(State state) {
        return stateRepository.save(state);
    }

    public List<State> getAllStates() {
        return stateRepository.findAll();
    }

    public Optional<State> getStateById(Long id) {
        return stateRepository.findById(id);
    }

    public State updateState(Long id, State updatedState) {
        Optional<State> existingState = stateRepository.findById(id);
        if (existingState.isPresent()) {
            State state = existingState.get();
            state.setStateName(updatedState.getStateName());
            return stateRepository.save(state);
        }
        return null;
    }

    public void deleteState(Long id) {
        stateRepository.deleteById(id);
    }
}
